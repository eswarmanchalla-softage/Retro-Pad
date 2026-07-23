from build123d import *
from ocp_vscode import show
import trimesh
import os 

with BuildPart() as geometry:
    
    # ==========================================
    # 1. MAIN OUTER BODY
    # ==========================================
    # Base profile used for the body and the cavities
    with BuildSketch() as base_sk:
        Rectangle(width=1350, height=530)
        chamfer(base_sk.vertices(), length=104.29)
        
    # Extrude the bottom thicker outer wall
    extrude(amount=96)
    
    # Apply the 30mm chamfer to the bottom edge
    bottom_face = geometry.faces().sort_by(Axis.Z)[0]
    chamfer(bottom_face.edges(), length=30)
    
    # Extrude the top thinner outer wall (Height = 98.24)
    with BuildSketch(Location((0, 0, 96))):
        add(base_sk)
    extrude(amount=98.24)
    
    # ==========================================
    # 2. INTERNAL CAVITIES & OUTER CUTS(SUBTRACTION)
    # ==========================================
    # Main Inner Cavity: 
    # Removes the internal volume (-20 offset) from the 30mm floor to the very top.
    with BuildSketch(Location((0, 0, 30))):
        add(base_sk)
        offset(amount=-20)
    extrude(amount=164.24 + 1, mode=Mode.SUBTRACT)
    
    # Outer Ledge Cut: 
    # Removes the external 10mm of material starting above the 96mm height.
    with BuildSketch(Location((0, 0, 96))):
        add(base_sk) # Add the full outer profile
        with BuildSketch(mode=Mode.SUBTRACT):
            add(base_sk)
            offset(amount=-10) # Subtract the inner boundary to create a 10mm thick outer ring
    extrude(amount=98.24 + 1, mode=Mode.SUBTRACT)

    # ==========================================
    # 3. INTERNAL FEATURES & CUTOUTS
    # ==========================================
    # Elliptical Rings 
    with BuildSketch(Location((-380.25, 10, 30)), Location((380.25, 10, 30))):
        Ellipse(x_radius=209.71/2, y_radius=180.15/2)
        # Subtracting an inner ellipse to make it a hollow ring (Assuming 10mm thick)
        Ellipse(x_radius=209.71/2 - 10, y_radius=180.15/2 - 10, mode=Mode.SUBTRACT)
    extrude(amount=30)
    
    # Four Small Pegs 
    peg_locs = [
        Location((-525, 135, 30)), Location((525, 135, 30)),
        Location((-525, -115, 30)), Location((525, -115, 30))
    ]
    with Locations(*peg_locs):
        Cylinder(radius=50/2, height=30, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # Stack the thinner 134.238mm top part directly on top
        with Locations((0, 0, 30)): 
            Cylinder(radius=20/2, height=134.238, align=(Align.CENTER, Align.CENTER, Align.MIN))
            
    # One Large Front Peg 
    with Locations((0, -115, 30)):
        Cylinder(radius=80/2, height=30, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((0, 0, 30)):
            Cylinder(radius=50/2, height=134.238, align=(Align.CENTER, Align.CENTER, Align.MIN))
            
    # Front Edge Cutout 
    with Locations((0, 530/2, 96 + 98.24)):
        # Width is 200 to ensure it punches completely through the wall
        Box(length=370.4, width=200, height=148.25, 
            align=(Align.CENTER, Align.CENTER, Align.MAX), 
            mode=Mode.SUBTRACT)


# Scale down to 10% of the original size
Final_Geometry = geometry.part.scale(0.1)  

# Send the geometry to the OCP CAD Viewer in VS Code
show(Final_Geometry)

# Export a TEMPORARY STL into the retro_pad folder
temp_filename = "retro_pad/temp_bottom_shell.stl"
export_stl(Final_Geometry, temp_filename)


# ==========================================
# TRIMESH VOLUMETRIC ANALYSIS & ALIGNMENT
# ==========================================

# Replace this with the actual absolute path to your original folder
original_path = "/Users/softage/Downloads/Softage Projects/Build123/RetroPad - Bottom Shell.stl"
final_export_path = "retro_pad/Retro_Pad_Bottom_Shell.stl" 

# Load the STL files
original = trimesh.load(original_path)
candidate = trimesh.load(temp_filename)

# Calculate the distance between the two centers of mass and move the candidate
offset = original.center_mass - candidate.center_mass
candidate.apply_translation(offset)

# Calculate volumes
vol_original = original.volume
vol_candidate = candidate.volume

# Print the volumetric analysis
print(f"ORIGINAL VOLUME:       {vol_original:.2f}")
print(f"CANDIDATE VOLUME:      {vol_candidate:.2f}")
print("-" * 40)

# Calculate Volumetric Difference
abs_diff = abs(vol_original - vol_candidate)
print(f"ABSOLUTE DIFFERENCE:   {abs_diff:.2f}")

perc_diff = (abs_diff / vol_original) * 100
print(f"PERCENTAGE DIFFERENCE: {perc_diff:.4f} %")
print("-" * 40)

# Calculate Symmetric Difference (Non-overlapping volume)
diff_original = original.difference(candidate)
diff_candidate = candidate.difference(original)

sym_diff_volume = diff_original.volume + diff_candidate.volume
print(f"SYMMETRIC DIFFERENCE:  {sym_diff_volume:.2f}")

# Calculate Symmetric Difference Percentage
sym_perc_diff = (sym_diff_volume / vol_original) * 100
print(f"SYMMETRIC % DIFFERENCE: {sym_perc_diff:.4f} %")
print("-" * 40)

# Export the final ALIGNED geometry and clean up the temporary file
candidate.export(final_export_path)
os.remove(temp_filename)
print(f"Aligned model successfully saved to: {final_export_path}")