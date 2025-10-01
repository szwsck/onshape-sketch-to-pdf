import sys
import asyncio
from collections import namedtuple

from pick import pick

from api_utils import _get_json, _get_blob, _post, _delete

Document = namedtuple('Document', ['id', 'name'])
Workspace = namedtuple('Workspace', ['id', 'name'])
PartStudio = namedtuple('PartStudio', ['id', 'name'])
Sketch = namedtuple('Sketch', ['id', 'name'])
Drawing = namedtuple('Drawing', ['id', 'name'])


async def export_sketch_to_pdf(document_id, workspace_id, part_studio_id, sketch_id, pdf_name):
    payload = {
        "drawingName": pdf_name,
        "size": "A0"
    }
    drawing = _post(f"/drawings/d/{document_id}/w/{workspace_id}/create", payload)
    print(f"{pdf_name}: Created drawing '{pdf_name}' with ID {drawing['id']}")

    payload = {
        "description": "Description string.",
        "jsonRequests": [
            {
                "messageName": "onshapeCreateViews",
                "formatVersion": "2021-01-01",
                "views": [{
                    "reference": {"elementId": part_studio_id, "sketchIds": [sketch_id], "isSketchOnly": True},
                    "orientation": "front",
                    "scale": {"scaleSource": "Custom", "numerator": 1, "denumerator": 1},
                    "viewType": "TopLevel",
                    "position": {"x": 23, "y": 16} # approx middle of A0 paper in inches
                }]
            }
        ]}
    modification_id = _post(f"/drawings/d/{document_id}/w/{workspace_id}/e/{drawing['id']}/modify", payload)['id']

    for _ in range(10):
        modification_status = _get_json(f"/drawings/modify/status/{modification_id}")
        if modification_status['requestState'] == 'DONE':
            break
        await asyncio.sleep(1)
    else:
        raise TimeoutError("Timed out while adding sketch to drawing")
    print(f"{pdf_name}: Added view of sketch to drawing")

    payload = {"formatName": "PDF"}
    translation_id = _post(f"/drawings/d/{document_id}/w/{workspace_id}/e/{drawing['id']}/translations", payload)['id']
    for _ in range(10):
        translation = _get_json(f"/translations/{translation_id}")
        if translation['requestState'] == 'DONE':
            blob_id = translation["resultElementIds"][0]
            break
        await asyncio.sleep(1)
    else:
        raise TimeoutError("Timed out while translating to PDF blob")
    print(f"{pdf_name}: Translated drawing to PDF format with blob ID {blob_id}")

    blob = _get_blob(f"/blobelements/d/{document_id}/w/{workspace_id}/e/{blob_id}")
    filename = f'out/{pdf_name}.pdf'
    with open(filename, 'wb') as f:
        f.write(blob)
    print(f"{pdf_name}: Downloaded PDF to {filename}")

    _delete(f"/elements/d/{document_id}/w/{workspace_id}/e/{blob_id}")
    print(f"{pdf_name}: Deleted temporary blob {blob_id}")

    _delete(f"/elements/d/{document_id}/w/{workspace_id}/e/{drawing['id']}")
    print(f"{pdf_name}: Deleted temporary drawing {drawing['id']}")


def get_document() -> Document:
    response = _get_json(f"/documents")
    documents = [Document(item['id'], item['name']) for item in response['items']]
    if len(documents) == 0:
        print("No documents found")
        sys.exit(1)

    options = [d.name for d in documents]
    if len(options) == 1:
        return documents[0]

    return documents[pick(options, title="Choose document:")[1]]


def get_workspace(document_id) -> Workspace:
    response = _get_json(f"/documents/d/{document_id}/workspaces")
    workspaces = [Workspace(item['id'], item['name']) for item in response]

    options = [w.name for w in workspaces]
    if len(options) == 1:
        return workspaces[0]

    return workspaces[pick(options, title="Choose workspace:")[1]]


def get_part_studio(document_id, workspace_id) -> PartStudio:
    elements = _get_json(f"/documents/d/{document_id}/w/{workspace_id}/elements")
    part_studios = [PartStudio(e['id'], e['name']) for e in elements if e['elementType'] == 'PARTSTUDIO']

    options = [p.name for p in part_studios]
    if len(options) == 1:
        return part_studios[0]

    return part_studios[pick(options, title="Choose part studio:")[1]]


def get_sketches(document_id, workspace_id, part_studio_id):
    response = _get_json(f"/partstudios/d/{document_id}/w/{workspace_id}/e/{part_studio_id}/features")
    sketches = [Sketch(f['featureId'], f['name']) for f in response['features'] if f['btType'] == 'BTMSketch-151']

    options = [s.name for s in sketches]
    if len(options) == 1:
        return [sketches[0]]

    selection = pick(
        options,
        title="Choose sketches to export:",
        multiselect=True,
        min_selection_count=1
    )
    selected_sketches = [sketches[s[1]] for s in selection]
    return selected_sketches


async def main():
    document = get_document()
    workspace = get_workspace(document.id)
    part_studio = get_part_studio(document.id, workspace.id)
    sketches = get_sketches(document.id, workspace.id, part_studio.id)

    tasks = (export_sketch_to_pdf(document.id, workspace.id, part_studio.id, s.id, s.name) for s in sketches)
    await asyncio.gather(*tasks)


if __name__ == "__main__":
    asyncio.run(main())
