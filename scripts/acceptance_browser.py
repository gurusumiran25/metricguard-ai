""""Real-browser acceptance checks for the MetricGuard Streamlit command centre.

Runs against the Compose stack after the scheduled pipeline has populated a batch.
This verifies browser-rendered navigation and key page content; it does not replace
manual visual review at desktop/mobile breakpoints.
"""
from __future__ import annotations

from pathlib import Path

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

BASE_URL = "http://127.0.0.1:8502"
ARTIFACT = Path("artifacts/browser-acceptance.png")
MOBILE_ARTIFACT = Path("artifacts/browser-acceptance-mobile.png")


def main() -> None:
    ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    MOBILE_ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    page_errors: list[str] = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
        page.on("pageerror", lambda error: page_errors.append(str(error)))
        try:
            response = page.goto(BASE_URL, wait_until="domcontentloaded", timeout=60_000)
            assert response is not None and response.status == 200, (
                f"Dashboard did not return HTTP 200: {None if response is None else response.status}"
            )
            page.get_by_role("heading", name="MetricGuard AI").wait_for(timeout=45_000)
            assert page.get_by_text("Autonomous Data Trust & Analytics Copilot", exact=False).count() > 0
            assert page.get_by_text("MetricGuard API is unavailable", exact=False).count() == 0
            print("PASS browser loaded the dashboard shell and application title")

            expected = [
                ("Business", "Governed KPI evidence"),
                ("Trust", "Quality and trust"),
                ("Incidents", "Incident centre"),
                ("Pipeline", "Recent automated generate"),
                ("Copilot", "MetricGuard AI assistant"),
            ]
            for tab_name, expected_text in expected:
                page.get_by_role("tab", name=tab_name, exact=False).click()
                page.get_by_text(expected_text, exact=False).wait_for(timeout=20_000)
                print(f"PASS tab navigation and rendered content: {tab_name}")

            copilot_tab = page.get_by_role("tab", name="Copilot", exact=False)
            copilot_tab.click()
            page.get_by_text("Why MetricGuard matters", exact=False).wait_for(timeout=20_000)
            page.get_by_text("Ask me about this batch", exact=False).wait_for(timeout=20_000)
            assert copilot_tab.get_attribute("aria-selected") == "true", "Desktop Copilot tab did not remain selected"
            page.wait_for_timeout(750)  # Allow BaseWeb's selected-tab indicator transition to settle before capture.
            assert not page_errors, f"Uncaught browser errors: {page_errors}"
            page.screenshot(path=str(ARTIFACT), full_page=True)
            print(f"PASS copilot greeting and prompts rendered; screenshot saved to {ARTIFACT}")

            mobile = browser.new_page(
                viewport={"width": 390, "height": 844},
                device_scale_factor=1,
                is_mobile=True,
                has_touch=True,
            )
            mobile_errors: list[str] = []
            mobile.on("pageerror", lambda error: mobile_errors.append(str(error)))
            mobile_response = mobile.goto(BASE_URL, wait_until="domcontentloaded", timeout=60_000)
            assert mobile_response is not None and mobile_response.status == 200, (
                f"Mobile dashboard did not return HTTP 200: {None if mobile_response is None else mobile_response.status}"
            )
            mobile.get_by_role("heading", name="MetricGuard AI").wait_for(timeout=45_000)
            mobile.get_by_text("Net revenue (INR)", exact=True).wait_for(timeout=30_000)
            mobile.get_by_text("Orders placed", exact=True).wait_for(timeout=10_000)
            mobile_metrics = mobile.locator('[data-testid="stMetric"]')
            assert mobile_metrics.count() >= 5, "Expected the five executive KPI cards on mobile"
            mobile_title_size = mobile.locator("h1").evaluate(
                "(element) => Number.parseFloat(getComputedStyle(element).fontSize)"
            )
            assert mobile_title_size <= 35, f"Mobile title was not compacted: {mobile_title_size}px"
            mobile_metric_radius = mobile_metrics.first.evaluate(
                "(element) => getComputedStyle(element).borderRadius"
            )
            assert mobile_metric_radius not in ("0px", "0"), "Mobile KPI cards are missing compact card styling"
            mobile_widths = mobile.evaluate(
                "() => ({viewport: window.innerWidth, document: document.documentElement.scrollWidth})"
            )
            assert mobile_widths["document"] <= mobile_widths["viewport"] + 2, (
                f"Mobile page has horizontal overflow: {mobile_widths}"
            )
            print("PASS mobile KPI cards, compact heading, card styling and no page-level horizontal overflow")
            for tab_name, expected_text in expected:
                mobile.get_by_role("tab", name=tab_name, exact=False).click()
                mobile.get_by_text(expected_text, exact=False).wait_for(timeout=20_000)
                print(f"PASS mobile tab navigation and rendered content: {tab_name}")
            mobile_copilot_tab = mobile.get_by_role("tab", name="Copilot", exact=False)
            mobile_copilot_tab.click()
            mobile.get_by_text("Ask me about this batch", exact=False).wait_for(timeout=20_000)
            assert mobile_copilot_tab.get_attribute("aria-selected") == "true", "Mobile Copilot tab did not remain selected"
            mobile.wait_for_timeout(750)  # Allow BaseWeb's selected-tab indicator transition to settle before capture.
            assert not mobile_errors, f"Uncaught mobile browser errors: {mobile_errors}"
            mobile.screenshot(path=str(MOBILE_ARTIFACT), full_page=True)
            print(f"PASS mobile viewport 390x844; screenshot saved to {MOBILE_ARTIFACT}")
            mobile.close()
        except (AssertionError, PlaywrightTimeoutError):
            page.screenshot(path=str(ARTIFACT), full_page=True)
            raise
        finally:
            browser.close()


if __name__ == "__main__":
    main()
