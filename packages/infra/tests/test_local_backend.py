from crypto_agent_infra.sandbox.local_backend import LocalSandbox


def test_local_sandbox_execute(tmp_path):
    sandbox = LocalSandbox(root_path=str(tmp_path))
    response = sandbox.execute("echo hello")
    assert response.exit_code == 0
    assert "hello" in response.output.strip()

def test_local_sandbox_upload_download(tmp_path):
    sandbox = LocalSandbox(root_path=str(tmp_path))
    filename = "test.txt"
    content = b"hello world"
    
    # Upload
    upload_resp = sandbox.upload_files([(filename, content)])
    assert len(upload_resp) == 1
    assert upload_resp[0].error is None
    assert (tmp_path / filename).exists()
    assert (tmp_path / filename).read_bytes() == content

    # Download
    download_resp = sandbox.download_files([filename])
    assert len(download_resp) == 1
    assert download_resp[0].error is None
    assert download_resp[0].content == content

def test_local_sandbox_inherited_write_read(tmp_path):
    sandbox = LocalSandbox(root_path=str(tmp_path))
    filename = "inherited.txt"
    content = "inherited content"
    
    # Write (BaseSandbox implementation uses execute)
    write_resp = sandbox.write(filename, content)
    assert write_resp.error is None
    assert (tmp_path / filename).exists()
    assert (tmp_path / filename).read_text(encoding="utf-8") == content

    # Read (BaseSandbox implementation uses execute)
    read_resp = sandbox.read(filename)
    # BaseSandbox.read returns content with line numbers
    assert "inherited content" in read_resp
    assert "1" in read_resp

def test_local_sandbox_ls_info(tmp_path):
    sandbox = LocalSandbox(root_path=str(tmp_path))
    (tmp_path / "file1.txt").touch()
    (tmp_path / "subdir").mkdir()
    
    files = sandbox.ls_info(".")
    filenames = [f["path"] for f in files]
    assert "./file1.txt" in filenames or "file1.txt" in filenames
    assert any(f["path"].endswith("subdir") and f.get("is_dir") for f in files)

def test_local_sandbox_security(tmp_path):
    sandbox = LocalSandbox(root_path=str(tmp_path))
    
    # Try to write outside root via upload
    upload_resp = sandbox.upload_files([("../outside.txt", b"bad")])
    assert upload_resp[0].error is not None
    assert upload_resp[0].error == "permission_denied"