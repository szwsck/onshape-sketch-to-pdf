import json
import time

import requests

BASE_URL = 'https://cad.onshape.com/api/v12'

def list_workspaces(document_id):
    response = requests.get(f"{BASE_URL}/documents/d/{document_id}/workspaces", auth=AUTH)
    return response.json()


def list_elements(document_id, workspace_id):
    response = requests.get(f"{BASE_URL}/documents/d/{document_id}/w/{workspace_id}/elements", auth=AUTH)
    return response.json()


def list_features(document_id, workspace_id, part_studio_id):
    response = requests.get(
        f"{BASE_URL}/partstudios/d/{document_id}/w/{workspace_id}/e/{part_studio_id}/features",
        auth=AUTH
    )
    return response.json()['features']


def create_drawing(document_id, workspace_id, name):
    payload = {
        "drawingName": name,
        "size": "A0"
    }
    response = requests.post(
        f"{BASE_URL}/drawings/d/{document_id}/w/{workspace_id}/create",
        json=payload,
        auth=AUTH
    )
    return response.json()


def add_view_to_drawing(document_id, workspace_id, drawing_id, part_studio_id, sketch_id):
    payload = {
        "description": "Description string.",
        "jsonRequests": [
            {
                "messageName": "onshapeCreateViews",
                "formatVersion": "2021-01-01",
                "views": [{
                    "reference": {
                        "elementId": part_studio_id,
                        "sketchIds": [sketch_id],
                        "isSketchOnly": True
                    },
                    "orientation": "front",
                    "scale": {
                        "scaleSource": "Custom",
                        "numerator": 1,
                        "denumerator": 1
                    },
                    "viewType": "TopLevel",
                    "position": {
                        "x": 23,
                        "y": 16
                    }
                }]
            }
        ]}

    response = requests.post(
        f"{BASE_URL}/drawings/d/{document_id}/w/{workspace_id}/e/{drawing_id}/modify",
        json=payload,
        auth=AUTH
    )

    return response.json()


def get_modification(modification_id):
    response = requests.get(
        f"https://cad.onshape.com/api/v6/drawings/modify/status/{modification_id}",
        auth=AUTH
    )
    return response.json()


def translate_to_pdf(document_id, workspace_id, drawing_id):
    payload = {"formatName": "PDF"}
    response = requests.post(
        f"{BASE_URL}/drawings/d/{document_id}/w/{workspace_id}/e/{drawing_id}/translations",
        json=payload,
        auth=AUTH,
    )
    return response.json()


def get_translation(translation_id):
    response = requests.get(
        f"{BASE_URL}/translations/{translation_id}",
        auth=AUTH
    )
    return response.json()

def delete_element(document_id, workspace_id, element):
    response = requests.delete(
        f"{BASE_URL}/elements/d/{document_id}/w/{workspace_id}/e/{element}",
        auth=AUTH
    )
    response.raise_for_status()

def get_blob(document_id, workspace_id, blob_id):
    response = requests.get(
        f"{BASE_URL}/blobelements/d/{document_id}/w/{workspace_id}/e/{blob_id}",
        auth=AUTH
    )
    return response.content
