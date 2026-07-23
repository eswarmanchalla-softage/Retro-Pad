from build123d import *
from ocp_vscode import show
import trimesh
import os 

with BuildPart() as geometry:
    
    # ==========================================
    # 1. MAIN OUTER BODY
    # ==========================================
    with BuildSketch() as base_sk:
        Rectangle(width=1350, height=530)
        chamfer(base_sk.vertices(), length=104.29)
        
    # Extrude the full height of the top shell (98.23)
    extrude(amount=128.23)
    
    # Apply the top chamfer 
    # (Using 11 based on the vertical dimension in the side view, adjust if asymmetric)
    top_face = geometry.faces().sort_by(Axis.Z)[-1]
    chamfer(top_face.edges(), length=30)
    
    # ==========================================
    # 2. MAIN INNER CAVITY (SUBTRACTION)
    # ==========================================
    # The top wall thickness is 20, so the cavity goes from Z=0 up to Z=78.23
    # Assuming a 10mm outer wall thickness
    with BuildSketch(Location((0, 0, 0))):
        add(base_sk)
        offset(amount=-10)
    extrude(amount=128.23 - 30, mode=Mode.SUBTRACT)

    # ==========================================
    # 3. TOP FACE CUTOUTS (D-PAD & BUTTONS)
    # ==========================================
    # D-Pad Cross Cutout
    with BuildSketch(Location((-380, 10.11, 98.23))):
        Rectangle(width=299.99, height=100.21) # Horizontal arm
        Rectangle(width=99.99, height=270)    # Vertical arm
    extrude(amount=30, mode=Mode.SUBTRACT)    # Cut completely through the 20mm top face

    # Four Button Cutouts (Diamond pattern spaced by 140.11 total -> 70.055 from center)
    button_centers = [
        Location((379.99, -74.89, 98.23)), Location((379.99, 95.11, 98.23)),
        Location((279.99, 10.11, 98.23)), Location((479.99, 10.11, 98.23))
    ]
    with Locations(*button_centers):
        # FIX: Changed height to positive 30 and align to Align.MIN
        Cylinder(radius=100/2, height=30, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # ==========================================
    # 4. INTERNAL FEATURES (PEGS & RINGS)
    # ==========================================
    # Extruding from the open bottom (Z=0) up to the inside ceiling (Z=78.23)
    
    # Four Corner Pegs
    peg_locs = [
        Location((-525, -115, -20)), Location((525, -115, -20)),
        Location((-525, 135, -20)), Location((525, 135, -20))
    ]
    with Locations(*peg_locs):
        Cylinder(radius=50/2, height=118.238, align=(Align.CENTER, Align.CENTER, Align.MIN))
        Cylinder(radius=22/2, height=118.238, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    with Locations((0, -115, -20)):
        Cylinder(radius=80/2, height=118.238, align=(Align.CENTER, Align.CENTER, Align.MIN))
        Cylinder(radius=52/2, height=118.238, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

   # ==========================================
    # D-PAD INNER RING (Elliptical)
    # ==========================================
    with BuildSketch(Location((-380, 10, 23.5))):
        # Outer ellipse (Inner radii + 20mm wall thickness)
        Ellipse(x_radius=(172.274), y_radius=(154.1) )
        
        # Inner ellipse subtraction (Exact dimensions provided)
        Ellipse(x_radius=162.274, y_radius=144.1, mode=Mode.SUBTRACT)
        
    extrude(amount=74.73)

    # Button Rings (with 10.17mm slots)
    with BuildSketch(*[Location((p.position.X, p.position.Y, 23.5)) for p in button_centers]):
        Circle(radius=50 + 10) # Assumed 10mm thickness 
        Circle(radius=50, mode=Mode.SUBTRACT)
    extrude(amount=74.73)
    
    # Cut the 10.17mm clearance slots into the button rings
    with BuildSketch(*[Location((p.position.X, p.position.Y, 23.5)) for p in button_centers]):
        Rectangle(width=20, height=150)
        Rectangle(width=150, height=20)
    extrude(amount=74.73, mode=Mode.SUBTRACT)

   # ==========================================
    # 5. FRONT CUTOUT
    # ==========================================
    # Anchored to the absolute front edge (-265) and cuts exactly 30mm inwards.
    # We make it slightly taller (+1) to guarantee a clean cut through the roof.
    with Locations((0, 530/2, 0)):
        Box(length=370.39, width=30, height=128.23 + 1, 
            align=(Align.CENTER, Align.MAX, Align.MIN), 
            mode=Mode.SUBTRACT)

    # ==========================================
    # 6. FRONT BAY ENCLOSURE
    # ==========================================
    # Anchor point is the front edge (-265) + the 30mm cutout = -235
    
   # 1. Add the solid outer walls
    # Align.MAX makes the 209.54 width grow inwards (from Y=235 down to Y=25.46)
    with Locations((0, 235, -20)):
        Box(length=352.4, width=209.54, height=148.23, 
            align=(Align.CENTER, Align.MAX, Align.MIN))
            
    # 2. Hollow out the inside
    with Locations((0, 235, -20)):
        Box(length=312.4, width=189.54, height=118.23, 
            align=(Align.CENTER, Align.MAX, Align.MIN), 
            mode=Mode.SUBTRACT)

# Scale down to 10% of the original size
Final_Geometry = geometry.part.scale(0.1)

# Send the geometry to the OCP CAD Viewer in VS Code
show(Final_Geometry)

# Export a TEMPORARY STL into the retro_pad folder
temp_filename = "retro_pad/temp_top_shell.stl"
export_stl(Final_Geometry, temp_filename)


# ==========================================
# TRIMESH VOLUMETRIC ANALYSIS & ALIGNMENT
# ==========================================

original_path = "/Users/softage/Downloads/Softage Projects/Build123/RetroPad - Top Shell.stl"
final_export_path = "retro_pad/Retro_Pad_Top_Shell.stl" 

original = trimesh.load(original_path)
candidate = trimesh.load(temp_filename)

# FIX 1: Align by the physical center of the bounding box, not the weight distribution.
orig_center = original.bounds.mean(axis=0)
cand_center = candidate.bounds.mean(axis=0)

offset = orig_center - cand_center
candidate.apply_translation(offset)

vol_original = original.volume
vol_candidate = candidate.volume

print(f"ORIGINAL VOLUME:       {vol_original:.2f}")
print(f"CANDIDATE VOLUME:      {vol_candidate:.2f}")
print("-" * 40)

abs_diff = abs(vol_original - vol_candidate)
print(f"ABSOLUTE DIFFERENCE:   {abs_diff:.2f}")

perc_diff = (abs_diff / vol_original) * 100
print(f"PERCENTAGE DIFFERENCE: {perc_diff:.4f} %")
print("-" * 40)

diff_original = original.difference(candidate)
diff_candidate = candidate.difference(original)

sym_diff_volume = diff_original.volume + diff_candidate.volume
print(f"SYMMETRIC DIFFERENCE:  {sym_diff_volume:.2f}")

sym_perc_diff = (sym_diff_volume / vol_original) * 100
print(f"SYMMETRIC % DIFFERENCE: {sym_perc_diff:.4f} %")
print("-" * 40)

# FIX 2: Export the shifted candidate so it drops perfectly onto the original in Blender
candidate.export(final_export_path)
if os.path.exists(temp_filename):
    os.remove(temp_filename)
print(f"Aligned model successfully saved for visual inspection: {final_export_path}")