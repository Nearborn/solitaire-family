"""v1.4.1 layout regression tests; standalone Pygame shim for headless CI.

No project engine or gameplay rules are changed by this UI patch.
"""
import sys
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if 'game' not in sys.modules:
    pkg = types.ModuleType('game')
    pkg.__path__ = [str(ROOT / 'game')]
    sys.modules['game'] = pkg

try:
    import pygame
    Rect = pygame.Rect
except ImportError:
    pygame = types.ModuleType('pygame')
    class Rect:
        def __init__(self, *args):
            if len(args) == 2:
                (x,y),(w,h) = args
            else:
                x,y,w,h = args
            self.x,self.y,self.width,self.height = map(int,(x,y,w,h))
        @property
        def left(self):return self.x
        @property
        def right(self):return self.x+self.width
        @property
        def top(self):return self.y
        @top.setter
        def top(self,value):self.y=int(value)
        @property
        def bottom(self):return self.y+self.height
        @property
        def center(self):return (self.x+self.width//2,self.y+self.height//2)
        @center.setter
        def center(self,value):
            self.x=int(value[0])-self.width//2
            self.y=int(value[1])-self.height//2
        @property
        def centery(self):return self.y+self.height//2
        def collidepoint(self,p):return self.left<=p[0]<self.right and self.top<=p[1]<self.bottom
        def colliderect(self,r):return self.left<r.right and self.right>r.left and self.top<r.bottom and self.bottom>r.top
    pygame.Rect = Rect
    pygame.SRCALPHA = 1
    class FakeSurface:
        def __init__(self,dim=(1,1),*args):self.width,self.height=dim
        def fill(self,*args):pass
        def get_width(self):return self.width
        def get_height(self):return self.height
        def get_rect(self, **kwargs):
            r=Rect(0,0,self.width,self.height)
            if 'center' in kwargs:r.center=kwargs['center']
            elif 'midleft' in kwargs:
                x,y=kwargs['midleft'];r.x=x;r.y=y-self.height//2
            return r
    pygame.Surface = FakeSurface
    class FakeFont:
        def __init__(self,path,size):self.px=size
        def size(self,text):return (int(len(text)*self.px*.51),self.get_height())
        def get_height(self):return int(self.px*.9)
        def get_linesize(self):return int(self.px*1.06)
        def render(self,text,*args):return FakeSurface(self.size(text))
    pygame.font=types.SimpleNamespace(Font=FakeFont)
    class MockDraw:
        rects=[]
        def rect(self,screen,col,rect,**kwargs):self.rects.append((rect,col))
        def circle(self,*args,**kwargs):pass
        def line(self,*args,**kwargs):pass
        def lines(self,*args,**kwargs):pass
        def polygon(self,*args,**kwargs):pass
    pygame.draw=MockDraw()
    pygame.transform=types.SimpleNamespace(smoothscale=lambda surf,dim: FakeSurface(dim))
    sys.modules['pygame']=pygame

from game.layout import Layout
from game.paint import Painter
from game.rules import KLONDIKE
from game.quick_rules import QUICK_RULES

class FakeScreen:
    def __init__(self,size):self.size=size;self.clips=[]
    def get_size(self):return self.size
    def blit(self,*args):pass
    def set_clip(self,rect):self.clips.append(rect)

class FakeGame:
    def __init__(self,name):
        self.current_variant=types.SimpleNamespace(name=name)
        self.rules_open=True
        self.rules_page=0
        self.seed=1234567
        self.stats=types.SimpleNamespace(totals=lambda *_:{'wins':7,'losses':3})

class UIV141Tests(unittest.TestCase):
    def test_picker_retina_not_hidden_by_top_controls(self):
        l=Layout(2868,1320,KLONDIKE)
        rows=l.picker_rows(24)
        self.assertEqual(len(rows),24)
        self.assertGreaterEqual(min(r.top for r in rows), l.rules_button.bottom+12)
        self.assertGreaterEqual(rows[0].height,55) # previously capped at 34
        self.assertEqual(l.picker_row_at(rows[0].center,24),0)
        self.assertEqual(l.picker_row_at(rows[-1].center,24),23)

    def test_picker_all_content_visible_and_touchable(self):
        for w,h in [(2868,1320),(2496,1160),(1694,895),(1180,500),(956,440),(800,360)]:
            l=Layout(w,h,KLONDIKE)
            panel=l.picker_panel(24)
            all_rects=l.picker_rows(24)+[r for _,r in l.picker_headers(24)]
            for i,r in enumerate(all_rects):
                self.assertGreaterEqual(r.left,panel.left)
                self.assertLessEqual(r.right,panel.right)
                self.assertGreaterEqual(r.top,panel.top)
                self.assertLessEqual(r.bottom,panel.bottom)
                if i<24:
                    self.assertEqual(l.picker_row_at(r.center,24),i)
            self.assertLessEqual(panel.bottom,h)

    @unittest.skipUnless(hasattr(pygame.draw, "rects"), "Fake drawing geometry test; actual rendering covered by web integration")
    def test_rules_content_controls_inside_sheet(self):
        for w,h in [(2868,1320),(1694,895),(956,440),(800,360)]:
            l=Layout(w,h,KLONDIKE)
            screen=FakeScreen((w,h))
            painter=Painter.__new__(Painter)
            painter.screen=screen
            painter.layout=l
            painter._draw_sheet_shadow=lambda *args:None
            for name in ('Australian Patience Temptation','Australian Patience (One Redeal)','FreeCell'):
                game=FakeGame(name)
                pygame.draw.rects=[]
                painter._draw_rules(game)
                panel=pygame.draw.rects[0][0]
                self.assertGreater(panel.top,l.rules_button.bottom,(w,h,name))
                self.assertLessEqual(panel.bottom,h,(w,h,name))
                self.assertLessEqual(panel.height,int(h*.90),(w,h,name))
                self.assertIn('replay',painter.rule_actions)
                self.assertIn('seed',painter.rule_actions)
                self.assertIn('next',painter.rule_actions)
                self.assertNotIn('back',painter.rule_actions)
                for action,rect in painter.rule_actions.items():
                    self.assertGreaterEqual(rect.left,panel.left)
                    self.assertLessEqual(rect.right,panel.right)
                    self.assertGreaterEqual(rect.top,panel.top)
                    self.assertLessEqual(rect.bottom,panel.bottom)
                game.rules_page=1
                painter._draw_rules(game)
                self.assertIn('back',painter.rule_actions)
                for _ in range(8):
                    if 'next' not in painter.rule_actions:
                        break
                    game.rules_page += 1
                    painter._draw_rules(game)
                self.assertNotIn('next',painter.rule_actions)

if __name__=='__main__':unittest.main()
