import os
import time
import sys
from playwright.sync_api import sync_playwright

def run_screenshot_flow():
    # Make sure screenshots folder exists
    os.makedirs("screenshots", exist_ok=True)
    
    print("Launching Playwright...")
    sys.stdout.flush()
    
    with sync_playwright() as p:
        # Launch browser
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 950})
        
        try:
            # 1. Open the page
            print("Navigating to Streamlit app at http://localhost:8502...")
            sys.stdout.flush()
            page.goto("http://localhost:8502")
            
            # Wait for app header to load
            print("Waiting for app interface to load...")
            sys.stdout.flush()
            page.wait_for_selector("text=ResearchFlow AI – Multi-Agent Research Assistant", timeout=30000)
            time.sleep(3)
            
            # Screenshot 1: main_ui_real.png
            print("Capturing main_ui_real.png...")
            sys.stdout.flush()
            page.screenshot(path="screenshots/main_ui_real.png")
            
            # 2. Fill the topic input
            print("Entering topic: 'Future of Electric Vehicles'...")
            sys.stdout.flush()
            # Find the text input for topic
            topic_input = page.get_by_placeholder("e.g. Future of Electric Vehicles, Quantum Computing Applications...")
            topic_input.fill("Future of Electric Vehicles")
            time.sleep(1)
            
            # Click "Run Workflow"
            print("Clicking 'Run Workflow' button...")
            sys.stdout.flush()
            run_btn = page.get_by_role("button", name="Run Workflow")
            run_btn.click()
            time.sleep(2)
            
            # Screenshot 2: workflow_running_real.png
            print("Capturing workflow_running_real.png...")
            sys.stdout.flush()
            page.screenshot(path="screenshots/workflow_running_real.png")
            
            # Wait for workflow completion (success notification)
            print("Waiting for workflow completion (up to 90 seconds)...")
            sys.stdout.flush()
            page.wait_for_selector("text=Report auto-saved successfully in examples directory!", timeout=90000)
            time.sleep(3)
            
            # Screenshot 4: final_report_real.png (Default tab is report writer tab)
            print("Capturing final_report_real.png...")
            sys.stdout.flush()
            page.screenshot(path="screenshots/final_report_real.png")
            
            # 3. Click the "Planner Output" tab
            print("Clicking 'Planner Output' tab...")
            sys.stdout.flush()
            
            # Streamlit tabs are buttons with role="tab"
            planner_tab = page.locator("button[role='tab']").filter(has_text="Planner Output")
            planner_tab.click()
            time.sleep(2)
            
            # Screenshot 3: planner_output_real.png
            print("Capturing planner_output_real.png...")
            sys.stdout.flush()
            page.screenshot(path="screenshots/planner_output_real.png")
            
            print("All Task 2 screenshots generated successfully!")
            sys.stdout.flush()
            
        except Exception as e:
            # Clean non-ASCII to prevent Windows terminal crash
            clean_error = str(e).encode('ascii', 'ignore').decode('ascii')
            print(f"Error during execution: {clean_error}")
            sys.stdout.flush()
            try:
                page.screenshot(path="screenshots/error_debug_task2.png")
                print("Error screenshot saved to screenshots/error_debug_task2.png")
                sys.stdout.flush()
            except Exception as se:
                print(f"Could not save error screenshot: {str(se)}")
                sys.stdout.flush()
            raise e
        finally:
            browser.close()

if __name__ == "__main__":
    run_screenshot_flow()
