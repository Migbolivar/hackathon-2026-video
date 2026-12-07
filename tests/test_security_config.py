import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_netlify_has_csp_header():
    toml = (ROOT / "netlify.toml").read_text(encoding="utf-8")
    assert "Content-Security-Policy" in toml, "Missing CSP header in netlify.toml"
    # Basic directives
    for token in ["default-src 'self'", "script-src 'self'", "frame-ancestors 'none'", "object-src 'none'"]:
        assert token in toml, f"Missing CSP directive: {token}"


def test_netlify_has_security_headers():
    toml = (ROOT / "netlify.toml").read_text(encoding="utf-8")
    for header in ["X-Frame-Options", "Permissions-Policy", "Strict-Transport-Security"]:
        assert header in toml, f"Missing security header: {header}"
    assert 'X-Frame-Options = "DENY"' in toml


if __name__ == "__main__":
    test_netlify_has_csp_header()
    print("OK: security config tests passed")

def test_frontend_escapes_dynamic_values():
    js = (ROOT / "frontend/js/app.js").read_text(encoding="utf-8")
    assert "const esc = (v)" in js, "Missing esc() sanitizer in app.js"
    assert "${esc(CLASS_LABELS[d.clase] || d.clase)}" in js
    assert "${esc(event.frame)}" in js

def test_no_global_state_exposure():
    js = (ROOT / "frontend/js/app.js").read_text(encoding="utf-8")
    assert "window.APP_STATE" not in js

def test_serve_local_binds_localhost():
    mjs = (ROOT / "tools/serve_local.mjs").read_text(encoding="utf-8")
    assert '0.0.0.0' not in mjs
    assert '127.0.0.1' in mjs

def test_requirements_lock_pinned():
    lock = (ROOT / "requirements.lock").read_text(encoding="utf-8")
    lines = [l.strip() for l in lock.splitlines() if l.strip() and not l.strip().startswith('#')]
    assert lines, "requirements.lock is empty"
    for line in lines:
        assert "==" in line, f"Unpinned dependency in requirements.lock: {line}"
        assert ">=" not in line and "<=" not in line and "~=" not in line

def test_pt_weights_not_tracked():
    gi = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert "*.pt" in gi
