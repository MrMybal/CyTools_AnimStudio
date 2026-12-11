"""Linux font integration for pinned CyUI 1.3.0, without changing its sources.

Roboto and Font Awesome Free come from imgui-bundle's licensed assets. The narrow
font-resolution hook lets CyUI use its existing merge/availability implementation.
No Microsoft font is copied or redistributed.
"""
from pathlib import Path
import sys


def configure_icons():
    if sys.platform!='linux':return
    import cyui as c
    from imgui_bundle import icons_fontawesome_6 as fa
    mapping={
        'play':'PLAY','pause':'PAUSE','stop':'STOP','record':'CIRCLE',
        'add':'PLUS','remove':'MINUS','trash':'TRASH_CAN','settings':'GEAR','search':'MAGNIFYING_GLASS',
        'folder':'FOLDER','open_file':'FOLDER_OPEN','save':'FLOPPY_DISK','undo':'ROTATE_LEFT','redo':'ROTATE_RIGHT',
        'volume':'VOLUME_HIGH','mute':'VOLUME_XMARK','edit':'PEN','close':'XMARK','check':'CHECK',
        'chevron_down':'CHEVRON_DOWN','chevron_up':'CHEVRON_UP','chevron_left':'CHEVRON_LEFT','chevron_right':'CHEVRON_RIGHT',
        'more':'ELLIPSIS','refresh':'ARROWS_ROTATE','zoom_in':'MAGNIFYING_GLASS_PLUS','zoom_out':'MAGNIFYING_GLASS_MINUS',
        'pin':'THUMBTACK','link':'LINK','lock':'LOCK','filter':'FILTER','loop':'REPEAT',
        'microphone':'MICROPHONE','headphone':'HEADPHONES','audio':'MUSIC','note':'MUSIC',
        'equalizer':'SLIDERS','library':'BOOK','tag':'TAG','star':'STAR','star_fill':'STAR',
        'view':'EYE','copy':'COPY','paste':'PASTE','cut':'SCISSORS','import_file':'FILE_IMPORT','export_file':'FILE_EXPORT',
        'power':'POWER_OFF','info':'CIRCLE_INFO','warning':'TRIANGLE_EXCLAMATION','grid':'TABLE_CELLS','ruler':'RULER',
        'connect':'PLUG','shuffle':'SHUFFLE','back':'ARROW_LEFT','forward':'ARROW_RIGHT','previous':'BACKWARD_STEP',
        'next':'FORWARD_STEP','sync':'ARROWS_ROTATE','dock_left':'ARROW_LEFT','dock_right':'ARROW_RIGHT',
        'dock_bottom':'ARROW_DOWN','new_window':'WINDOW_MAXIMIZE','back_to_window':'WINDOW_RESTORE',
        'full_screen':'EXPAND','menu':'BARS','touch':'HAND_POINTER','crop':'CROP_SIMPLE','trim':'SCISSORS',
        'download':'DOWNLOAD','presets':'SLIDERS','keyboard':'KEYBOARD','lightbulb':'LIGHTBULB','home':'HOUSE',
        'globe':'GLOBE','people':'USERS','contact':'ADDRESS_CARD','mail':'ENVELOPE','calendar':'CALENDAR',
        'clock':'CLOCK','cloud':'CLOUD','upload':'UPLOAD','sort':'SORT','view_all':'TABLE_CELLS','hide':'EYE_SLASH',
        'error':'CIRCLE_XMARK','help':'CIRCLE_QUESTION','brightness':'SUN','colour':'PALETTE','flag':'FLAG',
        'heart':'HEART','bug':'BUG','repair':'WRENCH','document':'FILE','code':'CODE','photo':'IMAGE',
        'camera':'CAMERA','video':'VIDEO','send':'PAPER_PLANE','share':'SHARE_NODES','rename':'PEN',
        'tiles':'TABLE_CELLS_LARGE','list':'LIST','status_circle':'CIRCLE',
    }
    for name,value in mapping.items():
        setattr(c.icon,name,getattr(fa,'ICON_FA_'+value,fa.ICON_FA_CIRCLE))


def load_fonts():
    import cyui as c
    if sys.platform!='linux':return c.load_fonts()
    import imgui_bundle
    fonts=Path(imgui_bundle.__file__).resolve().parent/'assets/fonts'
    icons=fonts/'Font_Awesome_6_Free-Solid-900.otf'
    if not icons.is_file() or not (fonts/'Roboto/Roboto-Regular.ttf').is_file():
        raise RuntimeError('Missing licensed Linux UI font assets; repair the application runtime.')
    original=c._windows_font
    c._windows_font=lambda name:str(icons) if name=='segmdl2.ttf' else ''
    try:c.load_fonts(fallback_folder=str(fonts/'Roboto'))
    finally:c._windows_font=original
