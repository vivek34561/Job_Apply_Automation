import time
import random
import os
import json
import re
from datetime import datetime
from playwright.sync_api import sync_playwright
from config import (
    USER_DATA_DIR,
    SEARCH_KEYWORDS,
    LOCATION,
    RESUME_PATH,
    ANSWER_MAP,
    BATCH_SIZE,
    MAX_APPLICATIONS_PER_RUN,
    STEP_DELAY_MIN,
    STEP_DELAY_MAX,
    JOB_DELAY_MIN,
    JOB_DELAY_MAX,
    DATE_POSTED,
    EXPERIENCE_LEVEL,
    DISTANCE
)
from llm_answerer import generate_answer_with_llm

from database import get_db_session, DBHistory

# ==========================================
# 1. APPLICATION LOGGING & SAVING HELPERS
# ==========================================
LOG_FILE = os.path.abspath("application_history.json")

def log_application_status(job_title, company_name, job_url, status, reason=""):
    """Saves application attempts, status, and failure reasons directly to Database."""
    user_email = os.getenv("CURRENT_USER_EMAIL", "vtemp4957@gmail.com")
    db = get_db_session()
    try:
        record = DBHistory(
            user_email=user_email,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            job_title=job_title or "Unknown Position",
            company=company_name or "Unknown Company",
            job_url=job_url or "",
            status=status,
            reason=reason
        )
        db.add(record)
        db.commit()
        print(f"[LOG] Recorded status [{status}] for {user_email} to database.")
    except Exception as e:
        db.rollback()
        print(f"[DB LOG ERROR] {e}")
    finally:
        db.close()

def dismiss_and_save_application(page, job_title, company_name, job_url, reason="Form error or unhandled step"):
    """Closes the Easy Apply modal, clicks 'Save' on the popup dialog, and logs details."""
    try:
        # Check if 'Save this application?' dialog is already visible
        save_btn = page.locator(
            "button[data-control-name='save_application_confirm_btn'], "
            "button.artdeco-modal__confirm-dialog-btn.artdeco-button--primary, "
            "button.artdeco-button--primary:has-text('Save'), "
            "div.artdeco-modal button:has-text('Save'), "
            "button[aria-label='Save application']"
        ).first

        if save_btn.count() == 0 or not save_btn.is_visible():
            # Click Dismiss (X) on easy apply modal to trigger Save popup
            dismiss_btn = page.locator(
                "div.jobs-easy-apply-modal button[aria-label='Dismiss'], "
                "button.artdeco-modal__dismiss, "
                "button[aria-label='Dismiss']"
            ).first
            if dismiss_btn.count() > 0 and dismiss_btn.is_visible():
                dismiss_btn.click()
                human_delay(1.5, 2.5)

        # Re-locate Save button on the confirmation dialog
        save_btn = page.locator(
            "button[data-control-name='save_application_confirm_btn'], "
            "button.artdeco-modal__confirm-dialog-btn.artdeco-button--primary, "
            "button.artdeco-button--primary:has-text('Save'), "
            "div.artdeco-modal button:has-text('Save'), "
            "button[aria-label='Save application']"
        ).first

        saved = False
        if save_btn.count() > 0 and save_btn.is_visible():
            save_btn.click()
            saved = True
            print(f"[SAVE] Application saved as draft for '{job_title}' ({company_name})!")
            human_delay(1.5, 2.5)
        else:
            # Fallback: click primary button inside artdeco-modal dialog
            primary_btn = page.locator("div.artdeco-modal button.artdeco-button--primary").first
            if primary_btn.count() > 0 and primary_btn.is_visible():
                primary_btn.click()
                saved = True
                print(f"[SAVE] Application saved as draft via primary button for '{job_title}'!")
                human_delay(1.5, 2.5)

        log_application_status(
            job_title=job_title,
            company_name=company_name,
            job_url=job_url,
            status="SAVED_DRAFT" if saved else "FAILED",
            reason=reason
        )
    except Exception as ex:
        print(f"[WARNING] Could not dismiss/save modal: {ex}")
        log_application_status(
            job_title=job_title,
            company_name=company_name,
            job_url=job_url,
            status="FAILED",
            reason=f"{reason} (Save error: {ex})"
        )

def get_form_validation_errors(page):
    """Returns a list of visible inline error messages inside the Easy Apply modal."""
    errors = []
    error_elems = page.locator(
        "div.jobs-easy-apply-modal .artdeco-inline-feedback__message, "
        "div.jobs-easy-apply-modal .fb-dash-form-element__error, "
        "div.jobs-easy-apply-modal [aria-invalid='true']"
    ).all()
    
    for elem in error_elems:
        try:
            if elem.is_visible():
                txt = elem.inner_text().strip()
                if txt and txt not in errors:
                    errors.append(txt)
        except Exception:
            continue
    return errors

# ==========================================
# 2. FORM FILLING CONTROLS
# ==========================================

def human_delay(min_sec=2, max_sec=4):
    """Adds randomized delay to simulate human actions and avoid bot triggers."""
    time.sleep(random.uniform(min_sec, max_sec))

def answer_form_fields(page):
    """Fills out text inputs, textareas, radio buttons, and dropdowns using ANSWER_MAP or LLM fallback."""
    # 1. Handle text inputs, numbers, phone numbers, and textareas
    inputs = page.locator(
        "div.jobs-easy-apply-modal input[type='text'], "
        "div.jobs-easy-apply-modal input[type='number'], "
        "div.jobs-easy-apply-modal input[type='tel'], "
        "div.jobs-easy-apply-modal textarea"
    ).all()
    
    for input_elem in inputs:
        try:
            input_id = input_elem.get_attribute("id") or ""
            label_text = ""
            if input_id:
                label_elem = page.locator(f"label[for='{input_id}']")
                if label_elem.count() > 0:
                    label_text = label_elem.inner_text().strip()
            if not label_text:
                label_text = (input_elem.get_attribute("aria-label") or "").strip()

            type_attr = (input_elem.get_attribute("type") or "text").lower()
            is_number_field = (
                type_attr == "number" or 
                any(w in label_text.lower() for w in ["year", "years", "gpa", "cgpa", "how many", "number", "experience", "notice", "ctc", "pkg", "salary"])
            )

            # If input is already filled with invalid format (e.g. "1 year" in a number field), clean it up!
            current_val = input_elem.input_value() or ""
            if current_val and is_number_field:
                nums = re.findall(r'\d+(?:\.\d+)?', current_val)
                if nums:
                    clean_val = nums[0].split('.')[0] if ('year' in label_text.lower() or type_attr == "number") else nums[0]
                    if clean_val != current_val:
                        input_elem.fill(clean_val)
                        continue
                if current_val:
                    continue
            elif current_val:
                continue

            matched = False
            # Match question keywords against ANSWER_MAP
            for question_key, answer_val in ANSWER_MAP.items():
                if question_key in label_text.lower():
                    val = str(answer_val)
                    if is_number_field:
                        nums = re.findall(r'\d+(?:\.\d+)?', val)
                        if nums:
                            val = nums[0].split('.')[0] if ('year' in label_text.lower() or type_attr == "number") else nums[0]
                    input_elem.fill(val)
                    human_delay(1.5, 2.5)
                    if "city" in label_text.lower() or "location" in label_text.lower():
                        # Handle typeahead dropdown
                        input_elem.press("ArrowDown")
                        human_delay(0.5, 1.0)
                        input_elem.press("Enter")
                        human_delay(0.5, 1.0)
                    matched = True
                    break

            # LLM Fallback if not matched in ANSWER_MAP
            if not matched and label_text:
                llm_ans = generate_answer_with_llm(label_text, field_type="number" if is_number_field else type_attr)
                if llm_ans:
                    val = str(llm_ans)
                    if is_number_field:
                        nums = re.findall(r'\d+(?:\.\d+)?', val)
                        if nums:
                            val = nums[0].split('.')[0] if ('year' in label_text.lower() or type_attr == "number") else nums[0]
                    input_elem.fill(val)
                    human_delay(1.5, 2.5)
                    if "city" in label_text.lower() or "location" in label_text.lower():
                        input_elem.press("ArrowDown")
                        human_delay(0.5, 1.0)
                        input_elem.press("Enter")
                        human_delay(0.5, 1.0)
        except Exception:
            continue

    # 2. Handle dropdown select menus
    selects = page.locator("div.jobs-easy-apply-modal select").all()
    for select_elem in selects:
        try:
            select_id = select_elem.get_attribute("id") or ""
            label_text = ""
            if select_id:
                label_elem = page.locator(f"label[for='{select_id}']")
                if label_elem.count() > 0:
                    label_text += " " + label_elem.inner_text()
            
            aria_label = select_elem.get_attribute("aria-label") or ""
            label_text += " " + aria_label
            
            try:
                parent_elem = select_elem.locator("xpath=ancestor::div[contains(@class, 'fb-dash-form-element') or contains(@class, 'jobs-easy-apply') or contains(@class, 'fb-dropdown') or contains(@class, 'form-component')][1]")
                if parent_elem.count() > 0:
                    label_text += " " + parent_elem.inner_text()
            except Exception:
                pass
                
            label_text = label_text.strip()
            matched = False

            for question_key, answer_val in ANSWER_MAP.items():
                if question_key in label_text.lower():
                    options = select_elem.locator("option").all()
                    selected = False
                    
                    try:
                        select_elem.select_option(label=str(answer_val))
                        selected = True
                    except Exception:
                        pass
                        
                    if not selected:
                        for opt in options:
                            try:
                                opt_text = opt.inner_text().strip()
                                opt_val = opt.get_attribute("value") or ""
                                if str(answer_val).lower() in opt_text.lower() or str(answer_val).lower() == opt_val.lower():
                                    select_elem.select_option(value=opt_val if opt_val else opt_text)
                                    selected = True
                                    break
                            except Exception:
                                continue

                    if not selected and len(options) > 1:
                        target_fallback = "Yes" if any(w in label_text.lower() for w in ["work", "experience", "authorized", "eligible"]) else "No"
                        for opt in options:
                            try:
                                opt_text = opt.inner_text().strip()
                                if target_fallback.lower() in opt_text.lower():
                                    opt_val = opt.get_attribute("value") or opt_text
                                    select_elem.select_option(value=opt_val)
                                    selected = True
                                    break
                            except Exception:
                                continue

                    human_delay(0.5, 1.5)
                    matched = True
                    break

            # LLM Fallback for Dropdowns
            if not matched and label_text:
                options = select_elem.locator("option").all()
                options_text_list = []
                for opt in options:
                    t = opt.inner_text().strip()
                    if t and "select" not in t.lower():
                        options_text_list.append(t)

                if options_text_list:
                    llm_ans = generate_answer_with_llm(label_text, field_type="dropdown", options=options_text_list)
                    if llm_ans:
                        try:
                            select_elem.select_option(label=str(llm_ans))
                        except Exception:
                            for opt in options:
                                try:
                                    opt_text = opt.inner_text().strip()
                                    if str(llm_ans).lower() in opt_text.lower():
                                        opt_val = opt.get_attribute("value") or opt_text
                                        select_elem.select_option(value=opt_val)
                                        break
                                except Exception:
                                    continue
                        human_delay(0.5, 1.5)
        except Exception:
            continue

    # 3. Handle radio button fieldsets
    radios = page.locator("div.jobs-easy-apply-modal fieldset").all()
    for fieldset in radios:
        try:
            legend = fieldset.locator("legend").inner_text().strip()
            matched = False
            for question_key, answer_val in ANSWER_MAP.items():
                if question_key in legend.lower():
                    option = fieldset.locator(f"label:has-text('{answer_val}')")
                    if option.count() > 0:
                        option.click()
                        human_delay(0.5, 1.5)
                        matched = True
                        break

            # LLM Fallback for Radio buttons
            if not matched and legend:
                labels = fieldset.locator("label").all()
                radio_options = [lbl.inner_text().strip() for lbl in labels if lbl.inner_text().strip()]
                if radio_options:
                    llm_ans = generate_answer_with_llm(legend, field_type="radio", options=radio_options)
                    if llm_ans:
                        opt_click = fieldset.locator(f"label:has-text('{llm_ans}')").first
                        if opt_click.count() > 0:
                            opt_click.click()
                            human_delay(0.5, 1.5)
        except Exception:
            continue

    # 4. Handle custom comboboxes / dropdown buttons
    comboboxes = page.locator("div.jobs-easy-apply-modal button[aria-haspopup='listbox'], div.jobs-easy-apply-modal div[role='combobox']").all()
    for combo in comboboxes:
        try:
            label_text = combo.inner_text() + " " + (combo.get_attribute("aria-label") or "")
            try:
                parent_elem = combo.locator("xpath=ancestor::div[contains(@class, 'fb-dash-form-element') or contains(@class, 'form-component')][1]")
                if parent_elem.count() > 0:
                    label_text += " " + parent_elem.inner_text()
            except Exception:
                pass

            label_text = label_text.strip()
            matched = False

            for question_key, answer_val in ANSWER_MAP.items():
                if question_key in label_text.lower():
                    combo.click()
                    human_delay(0.5, 1.0)
                    option = page.locator(f"div[role='option']:has-text('{answer_val}'), li:has-text('{answer_val}')").first
                    if option.count() > 0:
                        option.click()
                        human_delay(0.5, 1.0)
                    matched = True
                    break

            if not matched and label_text:
                combo.click()
                human_delay(0.5, 1.0)
                options = page.locator("div[role='option'], li").all()
                opt_texts = [opt.inner_text().strip() for opt in options if opt.inner_text().strip()]
                if opt_texts:
                    llm_ans = generate_answer_with_llm(label_text, field_type="dropdown", options=opt_texts)
                    if llm_ans:
                        option = page.locator(f"div[role='option']:has-text('{llm_ans}'), li:has-text('{llm_ans}')").first
                        if option.count() > 0:
                            option.click()
                            human_delay(0.5, 1.0)
        except Exception:
            continue

def check_and_handle_captcha(page):
    """Detects CAPTCHA or Security Verification pages and pauses indefinitely until user solves it."""
    captcha_indicators = [
        "iframe[src*='captcha']",
        "iframe[title*='recaptcha']",
        "iframe[src*='challenge']",
        "h1:has-text('Quick verification')",
        "h1:has-text('Security Check')",
        "div.captcha-container",
        "#captcha"
    ]
    
    url_lower = page.url.lower()
    is_captcha_url = any(keyword in url_lower for keyword in ["checkpoint", "challenge", "captcha", "security-check"])
    
    is_captcha_element = False
    for selector in captcha_indicators:
        try:
            if page.locator(selector).count() > 0 and page.locator(selector).first.is_visible():
                is_captcha_element = True
                break
        except Exception:
            continue

    if is_captcha_url or is_captcha_element:
        print("\n" + "=" * 60)
        print("[WARNING] CAPTCHA / SECURITY CHECK DETECTED!")
        print("Please solve the verification manually in the opened Chrome window.")
        print("The script will wait indefinitely until you complete it...")
        print("=" * 60 + "\n")
        
        poll_count = 0
        while True:
            poll_count += 1
            current_url = page.url.lower()
            still_captcha_url = any(k in current_url for k in ["checkpoint", "challenge", "captcha", "security-check"])
            still_captcha_elem = False
            for selector in captcha_indicators:
                try:
                    if page.locator(selector).count() > 0 and page.locator(selector).first.is_visible():
                        still_captcha_elem = True
                        break
                except Exception:
                    continue

            if not still_captcha_url and not still_captcha_elem:
                print("\n[SUCCESS] Security Check solved! Resuming automation...")
                human_delay(3, 5)
                return True

            if poll_count % 10 == 0:
                print("[INFO] Still waiting for CAPTCHA resolution in browser window...")

            time.sleep(2)

    return False

# ==========================================
# 3. MAIN BOT AUTOMATION LOOP
# ==========================================

def run_linkedin_bot():
    # Isolate Chrome profile per user so multiple users don't share the same LinkedIn session!
    user_email = os.getenv("CURRENT_USER_EMAIL", "vtemp4957@gmail.com")
    safe_email = user_email.replace("@", "_at_").replace(".", "_")
    user_chrome_dir = os.path.abspath(f"./chrome_profile_{safe_email}")

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=user_chrome_dir,
            headless=False,
            channel="chrome",
            args=["--start-maximized", "--disable-blink-features=AutomationControlled"],
            no_viewport=True,
        )

        page = context.pages[0] if context.pages else context.new_page()

        # Build base URL with persona and location
        search_url = (
            f"https://www.linkedin.com/jobs/search/?"
            f"keywords={SEARCH_KEYWORDS.replace(' ', '%20')}&"
            f"location={LOCATION.replace(' ', '%20')}&"
            f"f_AL=true"
        )
        # Add Date Posted
        if DATE_POSTED:
            search_url += f"&f_TPR={DATE_POSTED}"
        # Add Experience Level
        if EXPERIENCE_LEVEL:
            search_url += f"&f_E={EXPERIENCE_LEVEL}"
        # Add Distance
        if DISTANCE:
            search_url += f"&distance={DISTANCE}"

        page.goto(search_url)
        human_delay(3, 5)
        check_and_handle_captcha(page)

        if "login" in page.url or page.locator("a[href*='login']").count() > 0:
            print("Please log in to LinkedIn in the opened browser window...")
            page.wait_for_url("https://www.linkedin.com/feed/**", timeout=120000)
            page.goto(search_url)
            human_delay(3, 5)
            check_and_handle_captcha(page)

        target_batch = min(BATCH_SIZE, MAX_APPLICATIONS_PER_RUN)

        # Scroll down to load more job cards (infinite scroll)
        print("Scrolling to load more jobs...")
        last_count = 0
        for _ in range(8):
            job_cards = page.locator("li.jobs-search-results__list-item, div.job-card-container").all()
            if len(job_cards) >= target_batch:
                break
            if len(job_cards) == last_count and last_count > 0:
                pass # Try scrolling one more time just in case
            last_count = len(job_cards)
            
            # Scroll the jobs list pane
            page.evaluate("var pane = document.querySelector('.jobs-search-results-list'); if(pane) pane.scrollBy(0, 1500); else window.scrollBy(0, 1500);")
            human_delay(1.5, 3.0)

        job_cards = page.locator("li.jobs-search-results__list-item, div.job-card-container").all()
        print(f"Found {len(job_cards)} Easy Apply job listings.")
        print(f"[BATCH] Processing up to {target_batch} jobs in this session (Batch limit: {BATCH_SIZE}, Daily max: {MAX_APPLICATIONS_PER_RUN}).")

        applied_count = 0
        for idx, card in enumerate(job_cards[:target_batch]):
            job_title = "Unknown Position"
            company_name = "Unknown Company"
            job_url = page.url

            try:
                # Extract job details for logging
                try:
                    title_elem = card.locator("a.job-card-list__title, div.job-card-container__link, strong").first
                    if title_elem.count() > 0:
                        job_title = title_elem.inner_text().strip()
                    comp_elem = card.locator("span.job-card-container__primary-description, div.job-card-container__company-name, .artdeco-entity-lockup__subtitle").first
                    if comp_elem.count() > 0:
                        company_name = comp_elem.inner_text().strip()
                        # Clean up formatting like 'Company Name · Location'
                        if "·" in company_name:
                            company_name = company_name.split("·")[0].strip()
                        elif "\n" in company_name:
                            company_name = company_name.split("\n")[0].strip()
                except Exception:
                    pass

                card.scroll_into_view_if_needed()
                card.click()
                human_delay(3, 6)
                check_and_handle_captcha(page)
                job_url = page.url

                # Check for Easy Apply button
                easy_apply_btn = page.locator("button.jobs-apply-button:has-text('Easy Apply')").first
                if easy_apply_btn.count() == 0 or not easy_apply_btn.is_visible():
                    continue

                easy_apply_btn.click()
                human_delay(STEP_DELAY_MIN, STEP_DELAY_MAX)
                check_and_handle_captcha(page)

                modal = page.locator("div.jobs-easy-apply-modal")
                modal.wait_for(state="visible", timeout=5000)

                submitted = False
                max_steps = 6
                current_step = 0
                step_error_reason = ""

                while current_step < max_steps:
                    current_step += 1
                    answer_form_fields(page)

                    # Check for Resume upload if needed
                    file_input = modal.locator("input[type='file']")
                    if file_input.count() > 0 and os.path.exists(RESUME_PATH):
                        file_input.set_input_files(RESUME_PATH)
                        human_delay(2, 4)

                    # Navigation buttons
                    next_btn = modal.locator("button:has-text('Next'), button[aria-label='Continue to next step']")
                    review_btn = modal.locator("button:has-text('Review'), button[aria-label='Review your application']")
                    submit_btn = modal.locator("button:has-text('Submit application'), button[aria-label='Submit application']")

                    if submit_btn.count() > 0 and submit_btn.is_visible():
                        submit_btn.click()
                        print(f"[{idx + 1}/{target_batch}] Application submitted automatically for '{job_title}' ({company_name})!")
                        human_delay(2, 3)

                        # Click "Done" button on confirmation modal
                        done_btn = page.locator("button:has-text('Done'), button.artdeco-button:has-text('Done'), button[aria-label='Dismiss']").first
                        try:
                            if done_btn.count() > 0 and done_btn.is_visible():
                                done_btn.click()
                                human_delay(1.5, 2.5)
                        except Exception:
                            pass

                        submitted = True
                        applied_count += 1
                        log_application_status(
                            job_title=job_title,
                            company_name=company_name,
                            job_url=job_url,
                            status="APPLIED",
                            reason="Successfully submitted application"
                        )
                        human_delay(STEP_DELAY_MIN, STEP_DELAY_MAX)
                        break
                    elif review_btn.count() > 0 and review_btn.is_visible():
                        review_btn.click()
                        human_delay(STEP_DELAY_MIN, STEP_DELAY_MAX)
                    elif next_btn.count() > 0 and next_btn.is_visible():
                        next_btn.click()
                        human_delay(STEP_DELAY_MIN, STEP_DELAY_MAX)

                        # Check if Next failed due to form validation error
                        errors = get_form_validation_errors(page)
                        if errors:
                            step_error_reason = f"Form validation error: {', '.join(errors)}"
                            print(f"[WARNING] {step_error_reason}")
                            # Attempt auto-fix for numeric fields if error mentions number/whole number
                            if any("number" in err.lower() or "digit" in err.lower() for err in errors):
                                answer_form_fields(page)
                                next_btn.click()
                                human_delay(STEP_DELAY_MIN, STEP_DELAY_MAX)
                                errors_after = get_form_validation_errors(page)
                                if errors_after:
                                    step_error_reason = f"Unresolved form error: {', '.join(errors_after)}"
                                    break
                    else:
                        step_error_reason = "No Next, Review, or Submit button found"
                        break

                if not submitted:
                    if not step_error_reason:
                        step_error_reason = f"Reached step limit ({max_steps}) without submitting"
                    print(f"[WARNING] Application not completed for '{job_title}': {step_error_reason}")
                    dismiss_and_save_application(page, job_title, company_name, job_url, reason=step_error_reason)

                print(f"[{applied_count}/{target_batch}] Finished processing job #{idx + 1}. Pausing safety delay ({JOB_DELAY_MIN}-{JOB_DELAY_MAX}s)...")
                human_delay(JOB_DELAY_MIN, JOB_DELAY_MAX)

            except Exception as e:
                print(f"Skipping job #{idx + 1} due to error: {e}")
                dismiss_and_save_application(page, job_title, company_name, job_url, reason=str(e))
                human_delay(3, 6)

        print("\n" + "=" * 60)
        print(f"[DONE] Batch Complete! Successfully processed {applied_count} applications.")
        print(f"[INFO] Detailed status logs saved to: {LOG_FILE}")
        print("=" * 60 + "\n")
        context.close()

if __name__ == "__main__":
    run_linkedin_bot()