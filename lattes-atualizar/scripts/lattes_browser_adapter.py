"""Adapter Playwright para lotes aprovados no Lattes, restrito a domínio e verificação."""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

LATTES_HOSTS = {"lattes.cnpq.br", "www.lattes.cnpq.br", "buscatextual.cnpq.br"}
ALLOWED_FIELDS = {"title", "titulo", "doi", "year", "ano", "natureza", "authors", "autores"}
CSS_ESCAPE = re.compile(r"(['\"\\\[\].#>+~*=:^$|(),\s])")
CHALLENGE_MARKERS = (
    "captcha", "recaptcha", "código de segurança", "codigo de seguranca",
    "mfa", "2fa", "segundo fator", "two-factor", "one-time", "otp",
    "confirmação por", "confirmacao por", "confirmação em", "confirmacao em",
    "entrar", "fazer login", "sign in", "signin", "senha", "password",
    "sessão expirada", "sessao expirada", "session expired",
    "não autorizado", "nao autorizado", "unauthorized", "acesso negado",
    "currículo não encontrado", "curriculo nao encontrado", "curriculum not found",
)


class HumanChallenge(RuntimeError):
    pass


def build_plan(manifest: dict) -> list[dict]:
    if manifest.get("schema") != "lattes-batch-v1":
        raise ValueError("Manifesto incompatível.")
    return [
        {
            "key": item["key"],
            "sheet": item["sheet"],
            "row": item["row"],
            "fields": item["proposal"],
            "state": "aprovado" if item.get("authorized") is True else "bloqueado",
        }
        for item in manifest["items"]
    ]


def _norm(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip().lower()


def _css_quote(value: str) -> str:
    return CSS_ESCAPE.sub(lambda match: "\\" + match.group(1), value or "")


def _css_string(value: str) -> str:
    return '"' + re.sub(r'(["\\])', r"\\\1", value or "") + '"'


def _origin(url: str) -> str | None:
    parsed = urlsplit(url)
    try:
        port = parsed.port
    except ValueError:
        return None
    host = (parsed.hostname or "").lower().rstrip(".")
    if parsed.scheme != "https" or host not in LATTES_HOSTS or parsed.username or parsed.password:
        return None
    if port not in {None, 443}:
        return None
    return f"https://{host}"


def _ensure_lattes(page, origin: str) -> None:
    if _origin(page.url) != origin:
        raise HumanChallenge(f"PAUSA HUMANA: domínio Lattes alterado ou não autorizado: {page.url}")


def _safe_locator(page, selector: str):
    return page.locator(selector)


def discover_selectors(page) -> dict:
    """Descobre apenas campos autorizados e botões Salvar/Reabrir, com escaping CSS."""
    selectors = {}
    origin = _origin(page.url)
    if origin is None:
        return selectors
    for element in page.locator("input, textarea, select").all():
        element_id = _norm(element.get_attribute("id"))
        name = _norm(element.get_attribute("name"))
        aria = _norm(element.get_attribute("aria-label"))
        label_text = ""
        if element_id:
            label = page.locator(f"label[for={_css_string(element_id)}]")
            if label.count():
                label_text = label.first.inner_text(timeout=2_000)
        text = _norm(" ".join(part for part in (label_text, aria, name, element_id) if part))
        for key in ALLOWED_FIELDS:
            if key in text and key not in selectors:
                if element_id:
                    selectors[key] = f"#{_css_quote(element_id)}"
                elif name:
                    selectors[key] = f"[name={_css_string(name)}]"
                elif aria:
                    selectors[key] = f"[aria-label={_css_string(aria)}]"
                break
    for selector_name in ("save", "reopen"):
        candidates = page.get_by_role("button", name="Salvar" if selector_name == "save" else "Reabrir")
        if candidates.count():
            selectors[selector_name] = candidates.first
    return selectors


def has_human_challenge(page) -> bool:
    try:
        body = page.locator("body").inner_text(timeout=2_000).lower()
    except Exception:
        body = ""
    return any(marker in body for marker in CHALLENGE_MARKERS) or page.locator(
        "iframe[src*='recaptcha'], iframe[title*='reCAPTCHA'], iframe[src*='captcha'], iframe[title*='captcha']"
    ).count() > 0


def _fmt(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _click(page, selector) -> None:
    locator = selector if hasattr(selector, "click") else _safe_locator(page, selector)
    locator.click()


def execute_plan(page, plan: list[dict], selectors: dict, origin: str) -> list[dict]:
    results = []
    if not page.url.startswith(origin):
        raise HumanChallenge("PAUSA HUMANA: confirme currículo, domínio e sessão.")
    _ensure_lattes(page, origin)
    if has_human_challenge(page):
        raise HumanChallenge("PAUSA HUMANA: CAPTCHA, MFA, login, sessão ou currículo incorreto.")

    for item in plan:
        if item["state"] != "aprovado":
            results.append({**item, "state": "bloqueado", "reason": "sem autorizacao", "mismatches": []})
            continue

        _ensure_lattes(page, origin)
        if has_human_challenge(page):
            raise HumanChallenge(f"PAUSA HUMANA antes de {item['key']}.")

        fields = {k: v for k, v in item["fields"].items() if str(k).lower() in ALLOWED_FIELDS}
        locators = {k: selectors.get(k) for k in {str(field).lower() for field in fields}}
        locators = {k: v for k, v in locators.items() if v}
        missing = sorted({str(field).lower() for field in fields} - set(locators))
        save_selector = selectors.get("save")
        reopen_selector = selectors.get("reopen")

        if missing or not save_selector or not reopen_selector:
            results.append({
                **item,
                "state": "pendente",
                "reason": "campo, Salvar ou Reabrir não verificado",
                "observed": {},
                "mismatches": [{"field": field, "expected": None, "observed": None} for field in missing],
                "unverified_fields": sorted({str(field).lower() for field in fields}),
            })
            continue

        for field, value in fields.items():
            key = str(field).lower()
            locator = locators[key] if hasattr(locators[key], "fill") else _safe_locator(page, locators[key])
            locator.fill(_fmt(value))

        _ensure_lattes(page, origin)
        _click(page, save_selector)
        _ensure_lattes(page, origin)
        if has_human_challenge(page):
            raise HumanChallenge(f"PAUSA HUMANA após salvar {item['key']}.")
        _click(page, reopen_selector)
        _ensure_lattes(page, origin)
        if has_human_challenge(page):
            raise HumanChallenge(f"PAUSA HUMANA após reabrir {item['key']}.")

        observed = {}
        mismatches = []
        unverified = []
        for field, value in fields.items():
            key = str(field).lower()
            selector = locators[key]
            try:
                locator = selector if hasattr(selector, "input_value") else _safe_locator(page, selector)
                actual = locator.input_value()
            except Exception:
                actual = None
                unverified.append(str(field))
            if actual is None or str(actual).strip() != _fmt(value).strip():
                mismatches.append({"field": field, "expected": value, "observed": actual})
            observed[field] = actual

        _ensure_lattes(page, origin)
        verified = not missing and not mismatches and not unverified and bool(fields)
        results.append({
            **item,
            "state": "verificado" if verified else "pendente",
            "saved": True,
            "reopened": True,
            "observed": observed,
            "mismatches": mismatches,
            "unverified_fields": unverified,
            "domain_checked": True,
            "human_challenge_checked": True,
        })
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--url", type=str)
    parser.add_argument("--selectors", type=Path)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--confirm-human", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    plan = build_plan(manifest)
    if not args.execute:
        report = {"mode": "dry-run", "plan": plan}
    else:
        if not args.confirm_human:
            parser.error("Execução real exige --confirm-human.")
        if not args.url:
            parser.error("Execução real exige --url.")
        origin = _origin(args.url)
        if origin is None:
            parser.error("URL deve ser HTTPS em lattes.cnpq.br, www.lattes.cnpq.br ou buscatextual.cnpq.br.")
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            print("Instale Playwright: python -m pip install playwright", file=sys.stderr)
            return 2

        selectors = json.loads(args.selectors.read_text(encoding="utf-8")) if args.selectors else {}
        if selectors:
            selectors = {k: v for k, v in selectors.items() if k in ALLOWED_FIELDS | {"save", "reopen"}}

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=False)
            context = browser.new_context(locale="pt-BR")
            page = context.new_page()
            try:
                page.goto(args.url, wait_until="domcontentloaded")
                _ensure_lattes(page, origin)
                if not selectors:
                    selectors = discover_selectors(page)
                results = execute_plan(page, plan, selectors, origin)
                report = {"mode": "executed", "results": results}
            except HumanChallenge as error:
                report = {"mode": "paused", "plan": plan, "error": str(error)}
            finally:
                context.close()
                browser.close()

    if args.output.exists():
        parser.error("Escolha um arquivo de saída novo.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
