import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import onshape_api
from onshape_api import create_drawing
from tqdm import tqdm

document_id = '0e86e7bb638c6b05d6c10da1'


def process_panel(workspace_id, partstudio_id, sketch_id, panel_name, pbar):
    # Step 1: Create drawing
    drawing = create_drawing(document_id, workspace_id, panel_name)
    pbar.set_postfix_str("Created drawing")
    pbar.update(1)

    # Step 2: Add view to drawing and wait for completion
    modification_id = onshape_api.add_view_to_drawing(
        document_id, workspace_id, drawing['id'], partstudio_id, sketch_id
    )['id']
    pbar.set_postfix_str("Requested to add sketch to drawing...")
    pbar.update(1)
    for _ in range(10):
        modification_status = onshape_api.get_modification(modification_id)
        if modification_status['requestState'] == 'DONE':
            break
        time.sleep(1)
    else:
        raise TimeoutError("Timed out while adding sketch to drawing")
    pbar.set_postfix_str("Added sketch to drawing")
    pbar.update(1)

    # Step 3: Translate to PDF and wait for completion
    translation_id = onshape_api.translate_to_pdf(document_id, workspace_id, drawing['id'])['id']
    pbar.set_postfix_str("Requested to create PDF blob of drawing...")
    pbar.update(1)
    for _ in range(10):
        translation = onshape_api.get_translation(translation_id)
        if translation['requestState'] == 'DONE':
            blob_id = translation["resultElementIds"][0]
            break
        time.sleep(1)
    else:
        raise TimeoutError("Timed out while translating to PDF blob")
    pbar.set_postfix_str("Created PDF")
    pbar.update(1)

    # Step 4: Download PDF
    blob = onshape_api.get_blob(document_id, workspace_id, blob_id)
    filename = f'out/{panel_name}.pdf'
    with open(filename, 'wb') as f:
        f.write(blob)
    pbar.set_postfix_str(f"Saved PDF to {filename}")
    pbar.update(1)

    # Step 5: Cleanup - delete blob
    onshape_api.delete_element(document_id, workspace_id, blob_id)
    pbar.set_postfix_str("Deleted blob")
    pbar.update(1)

    # Step 6: Cleanup - delete drawing
    onshape_api.delete_element(document_id, workspace_id, drawing['id'])
    pbar.set_postfix_str("Completed")
    pbar.update(1)


def main():
    print("Initializing...")
    workspaces = onshape_api.list_workspaces(document_id)
    if len(workspaces) != 1:
        raise Exception(f"Expected 1 workspace, got {len(workspaces)}")
    workspace_id = workspaces[0]['id']
    print("✓ Found workspace")

    elements = onshape_api.list_elements(document_id, workspace_id)
    part_studios = [e for e in elements if e['elementType'] == 'PARTSTUDIO']
    if len(part_studios) != 1:
        raise Exception(f"Expected 1 part studio, got {len(part_studios)}")
    part_studio_id = part_studios[0]['id']
    print("✓ Found part studio")

    features = onshape_api.list_features(document_id, workspace_id, part_studio_id)
    sketches = [f for f in features if f['btType'] == 'BTMSketch-151']
    panel_sketches = [s for s in sketches if s['name'].startswith('Panel ')]
    print(f"✓ Found {len(panel_sketches)} panel sketches")

    with ThreadPoolExecutor(max_workers=len(panel_sketches)) as executor:
        # Submit all sketch processing tasks with their corresponding progress bars
        futures = []
        for i, sketch in enumerate(panel_sketches):
            panel_name = sketch['name'].removeprefix('Panel ')
            # Create a progress bar with fixed position that stays on screen
            pbar = tqdm(
                total=8,
                desc=f"Panel {panel_name}",
                bar_format='{desc}: |{bar:8}| {n_fmt}/{total_fmt} {postfix}',
            )
            futures.append(
                executor.submit(process_panel, workspace_id, part_studio_id, sketch['featureId'],
                                panel_name, pbar)
            )

        for future in as_completed(futures):
            future.result()

if __name__ == "__main__":
    main()
