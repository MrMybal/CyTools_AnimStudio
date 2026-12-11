"""Interactive perspective skeleton player; no graphics import in the Core."""
import math
import time
import numpy as np
from .motion import forward,empty_motion

class Player:
    def __init__(self):
        self.motion=None;self.frame=0.;self.playing=True;self.loop=True;self.speed=1.;self.last=time.monotonic()
        self.yaw=.6;self.pitch=.15;self.distance=3.5;self.target=np.array([0.,.9,0.]);self.free=False
        self.grid=True;self.scene=0

    def open(self,motion):
        self.motion=motion;self.frame=0.;self.fit()

    def fit(self):
        if self.motion:
            points,_=forward(self.motion,0);self.target=(points.min(axis=0)+points.max(axis=0))/2
            self.distance=max(.1,float(np.linalg.norm(np.ptp(points,axis=0)))*1.6)

    def draw(self,tr,label):
        from imgui_bundle import imgui as ui
        import cyui as c
        if self.motion is None:
            c.empty_state(tr('No animation loaded'),tr('Generate a motion or open a BVH / motion JSON.'),c.icon.play);return
        now=time.monotonic();dt=min(.1,now-self.last);self.last=now
        count=len(self.motion['rotations']);fps=self.motion['fps']
        if self.playing:
            self.frame+=dt*fps*self.speed
            if self.frame>=count:
                if self.loop:self.frame%=count
                else:self.frame=count-1;self.playing=False
        if c.begin_toolbar('##transport'):
            if c.icon_button(c.icon.pause if self.playing else c.icon.play,tr('Play / pause'),self.playing):self.playing=not self.playing
            ui.same_line()
            if c.icon_button(c.icon.stop,tr('First frame')):self.frame=0;self.playing=False
            ui.same_line()
            if c.icon_button(c.icon.loop,tr('Loop playback'),self.loop):self.loop=not self.loop
            ui.same_line()
            if c.icon_button(c.icon.view,tr('Frame skeleton (F)')):self.fit()
            ui.same_line();_,self.free=ui.checkbox(label('Free camera'),self.free)
            ui.same_line();_,self.grid=ui.checkbox(label('Grid'),self.grid)
        c.end_toolbar()
        changed,value=ui.slider_int(label('Frame'),int(self.frame),0,count-1)
        if changed:self.frame=float(value)
        ui.same_line();ui.text(f'{self.frame/fps:.2f} / {(count-1)/fps:.2f} s  |  {fps:g} fps')
        _,self.speed=ui.slider_float(label('Playback speed'),self.speed,.1,2.,'%.2fx')
        _,self.scene=ui.combo(label('Scene'),self.scene,[tr('Dark studio'),tr('Light studio'),tr('Outdoor')])
        origin=ui.get_cursor_screen_pos();avail=ui.get_content_region_avail();w=max(1.,avail.x);h=max(c.dp(180),avail.y-c.dp(28))
        ui.invisible_button('##skeleton-viewport',(w,h),ui.ButtonFlags_.mouse_button_left|ui.ButtonFlags_.mouse_button_right|ui.ButtonFlags_.mouse_button_middle)
        hovered=ui.is_item_hovered();active=ui.is_item_active();io=ui.get_io();draw=ui.get_window_draw_list();pal=c.palette()
        bg=[pal.bg0,pal.bg4,pal.bg2][self.scene];draw.add_rect_filled(origin,(origin.x+w,origin.y+h),ui.get_color_u32(bg))
        forward_vec=np.array([math.sin(self.yaw)*math.cos(self.pitch),math.sin(self.pitch),math.cos(self.yaw)*math.cos(self.pitch)])
        right=np.array([math.cos(self.yaw),0,-math.sin(self.yaw)]);up=np.cross(forward_vec,right)
        eye=self.target-forward_vec*self.distance
        if hovered or active:
            rotating=(ui.is_mouse_dragging(0) and not io.key_shift) or ui.is_mouse_dragging(1)
            if rotating:
                self.yaw-=io.mouse_delta.x*.008;self.pitch=float(np.clip(self.pitch+io.mouse_delta.y*.008,-1.55,1.55))
                if self.free:
                    new_direction=np.array([math.sin(self.yaw)*math.cos(self.pitch),math.sin(self.pitch),math.cos(self.yaw)*math.cos(self.pitch)])
                    self.target=eye+new_direction*self.distance
            if ui.is_mouse_dragging(2) or (io.key_shift and ui.is_mouse_dragging(0)):
                self.target+=(-right*io.mouse_delta.x+up*io.mouse_delta.y)*self.distance/max(h,1)
            if io.mouse_wheel:self.distance=max(1e-5,self.distance*math.exp(-io.mouse_wheel*.15))
            if not io.want_text_input:
                speed=dt*self.distance*(2 if io.key_shift else .6)*(.1 if io.key_alt else 1)
                for key,vector in [(ui.Key.w,forward_vec),(ui.Key.up_arrow,forward_vec),(ui.Key.s,-forward_vec),
                                   (ui.Key.down_arrow,-forward_vec),(ui.Key.a,-right),(ui.Key.left_arrow,-right),
                                   (ui.Key.d,right),(ui.Key.right_arrow,right),(ui.Key.space,up),(ui.Key.left_ctrl,-up)]:
                    if ui.is_key_down(key):self.target+=vector*speed
                if ui.is_key_pressed(ui.Key.f):self.fit()
        # Recompute after navigation; free mode moves the camera and target together.
        forward_vec=np.array([math.sin(self.yaw)*math.cos(self.pitch),math.sin(self.pitch),math.cos(self.yaw)*math.cos(self.pitch)])
        right=np.array([math.cos(self.yaw),0,-math.sin(self.yaw)]);up=np.cross(forward_vec,right);eye=self.target-forward_vec*self.distance
        def project(p):
            delta=np.asarray(p)-eye;z=delta@forward_vec
            if z<max(1e-6,self.distance*1e-5):return None
            scale=min(w,h)*.8/z
            return (origin.x+w/2+float(delta@right)*scale,origin.y+h/2-float(delta@up)*scale)
        draw.push_clip_rect(origin,(origin.x+w,origin.y+h),True)
        if self.grid:
            for i in range(-10,11):
                for a,b in [([i*.25,0,-2.5],[i*.25,0,2.5]),([-2.5,0,i*.25],[2.5,0,i*.25])]:
                    a,b=project(a),project(b)
                    if a and b:draw.add_line(a,b,ui.get_color_u32(pal.line),c.dp(1))
        points,_=forward(self.motion,int(self.frame));parents=self.motion['skeleton']['parents']
        for j in sorted(range(len(points)),key=lambda j:-float((points[j]-eye)@forward_vec)):
            p=parents[j];a=project(points[j])
            if a:
                if p>=0:
                    b=project(points[p])
                    if b:draw.add_line(a,b,ui.get_color_u32(pal.accent),c.dp(3))
                draw.add_circle_filled(a,c.dp(3.2),ui.get_color_u32(pal.text))
        draw.pop_clip_rect()
        c.text_faint(tr('Drag: orbit | wheel: zoom | middle: pan | WASD/arrows: move | F: frame'))
