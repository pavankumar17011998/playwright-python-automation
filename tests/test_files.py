import os
from pathlib import Path
from playwright.sync_api import Page, expect
from pages.demo_page import DemoAppPage


def test_file_upload(page: Page, tmp_path: Path):
    """Example 1: Uploading a file and asserting upload status."""
    demo_page = DemoAppPage(page)
    demo_page.load()

    # Create a temporary file to upload
    sample_file = tmp_path / "test_doc.txt"
    sample_file.write_text("Playwright file upload test content")

    # Upload file
    demo_page.file_uploader.set_input_files(str(sample_file))

    # Assert that UI reflects uploaded file name
    expect(demo_page.upload_status).to_have_text("Uploaded: test_doc.txt")


def test_file_download(page: Page, tmp_path: Path):
    """Example 2: Triggering file download and asserting downloaded file existence."""
    demo_page = DemoAppPage(page)
    demo_page.load()

    # Wait for download event when clicking download link
    with page.expect_download() as download_info:
        demo_page.download_link.click()

    download = download_info.value

    # Assert suggested filename
    assert download.suggested_filename == "sample_report.txt"

    # Save to disk and assert file existence
    save_path = tmp_path / download.suggested_filename
    download.save_as(str(save_path))
    assert save_path.exists()


def test_file_download_and_verify_content(page: Page, tmp_path: Path):
    """Example 3: Downloading a CSV report, validating non-empty file size, and verifying inner contents."""
    demo_page = DemoAppPage(page)
    demo_page.load()

    # Trigger CSV file download
    with page.expect_download() as download_info:
        demo_page.download_csv_link.click()

    download = download_info.value

    # 1. Assert expected filename
    assert download.suggested_filename == "user_report.csv"

    # 2. Save file into temporary test directory
    downloaded_file = tmp_path / download.suggested_filename
    download.save_as(str(downloaded_file))

    # 3. Assert file exists on disk
    assert downloaded_file.exists()

    # 4. Assert file size is greater than 0 bytes (not empty)
    assert downloaded_file.stat().st_size > 0

    # 5. Read downloaded file contents and verify expected data rows
    file_content = downloaded_file.read_text(encoding="utf-8")
    assert "ID,Name,Status" in file_content
    assert "1,Alice,Active" in file_content
    assert "2,Bob,Pending" in file_content
