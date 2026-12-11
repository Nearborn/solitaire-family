"""Optional pure-Python geometry smoke check when pygame is unavailable.

Can run in Juno too. Pygame is shimmed only within this standalone process.
"""
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if 'game' not in sys.modules:
    pkg = types.ModuleType('game')
    pkg.__path__ = [str(ROOT / 'game')]
    sys.modules['game'] = pkg

try:
    import pygame
except ImportError:
    fake = types.ModuleType('pygame')
    class Rect:
        def __init__(self,x,y,w,h):
            self.x,self.y,self.width,self.height=x,y,w,h
        @property
        def left(self):return self.x
        @property
        def right(self):return self.x+self.width
        @property
        def top(self):return self.y
        @top.setter
        def top(self,value):self.y=value
        @property
        def bottom(self):return self.y+self.height
        @property
        def center(self):return (self.x+self.width//2,self.y+self.height//2)
        @center.setter
        def center(self,pos):self.x=pos[0]-self.width//2;self.y=pos[1]-self.height//2
        def collidepoint(self,p):return self.left<=p[0]<self.right and self.top<=p[1]<self.bottom
        def colliderect(self,other):return self.left<other.right and self.right>other.left and self.top<other.bottom and self.bottom>other.top
        def __repr__(self):return f'Rect({self.x},{self.y},{self.width},{self.height})'
    fake.Rect=Rect
    sys.modules['pygame']=fake

from game.rules import VARIANTS,SPECIAL_VARIANTS
from game.catalog import ordered_variants
from game.layout import Layout,CHROME_LEADING,CHROME_TRAILING

for w,h in [(956,440),(1132,525),(1694,895),(800,360),(1180,500)]:
    for variant in ordered_variants(VARIANTS+SPECIAL_VARIANTS):
        L=Layout(w,h,variant)
        buttons=[L.undo_button,L.new_button,L.hint_button,L.variant_button,L.rules_button]
        for b in buttons:
            assert b.left>=CHROME_LEADING-1 and b.right<=w-CHROME_TRAILING+2, (w,h,variant.name,b)
        for a,b in zip(buttons,buttons[1:]):
            assert a.right<=b.left, (variant.name,a,b)
        if variant.name=='Klondike':
            panel=L.picker_panel(24)
            rows=L.picker_rows(24)
            headers=L.picker_headers(24)
            assert len(rows)==24 and len(headers)==6
            assert all(panel.left<=r.left and r.right<=panel.right and panel.top<=r.top and r.bottom<=panel.bottom for r in rows+ [z for _,z in headers]), (w,h,panel,rows,headers)
            for i in range(len(rows)):
                for j in range(i+1,len(rows)):
                    assert not rows[i].colliderect(rows[j]),(w,h,i,j)
    print('Geometry OK',w,h)
