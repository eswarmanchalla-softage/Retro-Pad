
from build123d import *
from ocp_vscode import show
import trimesh
import os 

with BuildPart() as geometry:
    
    # 1. Create the bottom base cross (Height = 20)
    with BuildSketch(Location((0, 0, 0))):
        Rectangle(width=293.988, height=94.212) 
        Rectangle(width=93.988, height=264) 
    extrude(amount=20)
    
    # 2. Create the middle elliptical flange (Height = 44.738)
    with BuildSketch(Location((0, 0, 20))):
        Ellipse(x_radius=160.29, y_radius=142.09) 
    extrude(amount=44.738)
        
    # 3. Create the top cross (Height = 80 straight + 10 chamfer = 90)
    with BuildSketch(Location((0, 0, 20 + 44.738))):
        Rectangle(width=293.988, height=94.212)
        Rectangle(width=93.988, height=264)
    extrude(amount=90)
    
    # 4. Apply the 10mm chamfer to the top edge
    top_face = geometry.faces().sort_by(Axis.Z)[-1]
    chamfer(top_face.edges(), length=10)

# Scale down to 10% of the original size
Final_Geometry = geometry.part.scale(0.1)  

# Send the geometry to the OCP CAD Viewer in VS Code
show(Final_Geometry)

# Export a TEMPORARY STL into the retro_pad folder
temp_filename = "retro_pad/temp_dpad.stl"
export_stl(Final_Geometry, temp_filename)


# ==========================================
# TRIMESH VOLUMETRIC ANALYSIS & ALIGNMENT
# ==========================================

# Replace this with the actual absolute path to your original folder
original_path = "/Users/softage/Downloads/Softage Projects/Build123/RetroPad - D-Pad.stl"

# Set the final export path to be inside the retro_pad folder
final_export_path = "retro_pad/Retro_Pad_DPad.stl" 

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
