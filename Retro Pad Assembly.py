from build123d import *
from ocp_vscode import show

# ==========================================
# 1. TRANSLATION CONTROLS (X, Y, Z)
# ==========================================
offset_bottom = (0, 0, 0)
offset_top    = (0, 0, 0)
offset_dpad   = (0, 0, 0)

# Since the imported button is already positioned at the TOP hole, 
# we leave the Top Button offset at 0, and move the rest relative to it!
offset_btn_3  = (0, 0, 0)  # Top Button (Already sitting at Y=95.11)

# Bottom Button: Exactly 170mm straight down from the top (-74.89 - 95.11)
offset_btn_1  = (0, -17, 0) 

# Right Button: 100mm to the right, and 85mm down from the top
offset_btn_2  = (10, -8.5, 0) 

# Left Button: 100mm to the left, and 85mm down from the top
offset_btn_4  = (-10, -8.5, 0) 

# ==========================================
# 2. LOAD STL FILES
# ==========================================
bottom = import_stl("retro_pad/Retro_Pad_Bottom_Shell.stl")
top    = import_stl("retro_pad/Retro_Pad_Top_Shell.stl")
dpad   = import_stl("retro_pad/Retro_Pad_DPad.stl")
btn    = import_stl("retro_pad/Retro_Pad_Button.stl")

# ==========================================
# 3. APPLY OFFSETS & DUPLICATE BUTTONS
# ==========================================
asm_bottom = Location(offset_bottom) * bottom
asm_top    = Location(offset_top) * top
asm_dpad   = Location(offset_dpad) * dpad

asm_btn_1 = Location(offset_btn_1) * btn
asm_btn_2 = Location(offset_btn_2) * btn
asm_btn_3 = Location(offset_btn_3) * btn
asm_btn_4 = Location(offset_btn_4) * btn

# ==========================================
# 4. SEND TO CAD VIEWER
# ==========================================
show(
    asm_bottom, asm_top, asm_dpad, asm_btn_1, asm_btn_2, asm_btn_3, asm_btn_4,
    names=["Bottom Shell", "Top Shell", "D-Pad", "Button Bottom", "Button Right", "Button Top", "Button Left"],
    colors=["#4a4a4a", "#d3d3d3", "#222222", "#ff0044", "#eedd00", "#0044ff", "#00dd44"],
    alphas=[0.75] 
)

# ==========================================
# 5. EXPORT FULL ASSEMBLY TO STL
# ==========================================
# Group all the translated parts into a single Compound shape
full_assembly = Compound(children=[
    asm_bottom, asm_top, asm_dpad, 
    asm_btn_1, asm_btn_2, asm_btn_3, asm_btn_4
])

export_path = "retro_pad/Retro_Pad_Full_Assembly.stl"
export_stl(full_assembly, export_path)
print(f"Assembly successfully exported to: {export_path}")