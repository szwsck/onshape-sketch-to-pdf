# OnShape Sketch PDF Exporter

A script for exporting sketches from OnShape CAD documents to PDF files.

## Setup

This tool requires OnShape API credentials to function.

1. Log in to your OnShape account
2. Go to your account settings
3. Navigate to the "Developer" section
4. Create a new API key pair
5. Copy the access key and secret key to your configuration
6. Set the following environment variables:
    ```bash
    export ONSHAPE_ACCESS_KEY="your_access_key_here"
    export ONSHAPE_SECRET_KEY="your_secret_key_here"
    ```

## Running

```bash
uv python main.py
```

Script will prompt for the document and sketches you want to export.