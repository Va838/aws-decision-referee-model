"""
Integration tests for AWS Decision Referee
Tests complete user workflows from input to output and validates API contract between frontend and backend.
"""

import pytest
import json
import time
import requests
import subprocess
import threading
import signal
import os
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, WebDriverException


class TestIntegration:
    """Integration test suite for complete frontend-backend workflows."""
    
    @classmethod
    def setup_class(cls):
        """Set up test environment with backend server and frontend."""
        cls.backend_process = None
        cls.frontend_server = None
        cls.driver = None
        cls.backend_url = "http://localhost:5000"
        cls.frontend_url = "http://localhost:8080"
        
        # Start backend server
        cls._start_backend_server()
        
        # Start frontend server
        cls._start_frontend_server()
        
        # Set up Selenium WebDriver
        cls._setup_webdriver()
        
        # Wait for servers to be ready
        cls._wait_for_servers()
    
    @classmethod
    def teardown_class(cls):
        """Clean up test environment."""
        if cls.driver:
            cls.driver.quit()
        
        if cls.backend_process:
            cls.backend_process.terminate()
            cls.backend_process.wait()
        
        if cls.frontend_server:
            cls.frontend_server.terminate()
            cls.frontend_server.wait()
    
    @classmethod
    def _start_backend_server(cls):
        """Start the Flask backend server."""
        try:
            # Change to backend directory and start server
            backend_dir = Path(__file__).parent / "backend"
            cls.backend_process = subprocess.Popen(
                ["python", "app.py"],
                cwd=backend_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            time.sleep(3)  # Give server time to start
        except Exception as e:
            pytest.fail(f"Failed to start backend server: {e}")
    
    @classmethod
    def _start_frontend_server(cls):
        """Start a simple HTTP server for the frontend."""
        try:
            frontend_dir = Path(__file__).parent / "frontend"
            cls.frontend_server = subprocess.Popen(
                ["python", "-m", "http.server", "8080"],
                cwd=frontend_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            time.sleep(2)  # Give server time to start
        except Exception as e:
            pytest.fail(f"Failed to start frontend server: {e}")
    
    @classmethod
    def _setup_webdriver(cls):
        """Set up Selenium WebDriver with Chrome."""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")  # Run in headless mode for CI
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            
            cls.driver = webdriver.Chrome(options=chrome_options)
            cls.driver.implicitly_wait(10)
        except Exception as e:
            pytest.skip(f"Chrome WebDriver not available: {e}")
    
    @classmethod
    def _wait_for_servers(cls):
        """Wait for both servers to be ready."""
        # Wait for backend
        for _ in range(30):  # 30 second timeout
            try:
                response = requests.get(f"{cls.backend_url}/api/health", timeout=1)
                if response.status_code == 200:
                    break
            except requests.RequestException:
                time.sleep(1)
        else:
            pytest.fail("Backend server failed to start within timeout")
        
        # Wait for frontend
        for _ in range(30):  # 30 second timeout
            try:
                response = requests.get(cls.frontend_url, timeout=1)
                if response.status_code == 200:
                    break
            except requests.RequestException:
                time.sleep(1)
        else:
            pytest.fail("Frontend server failed to start within timeout")

    def test_complete_decision_analysis_workflow(self):
        """
        Test complete user workflow from input selection to results display.
        
        **Validates: All requirements**
        """
        # Navigate to the application
        self.driver.get(self.frontend_url)
        
        # Wait for page to load
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.ID, "decision-form"))
        )
        
        # Fill out the form with valid inputs
        self._fill_decision_form({
            "decision_domain": "compute",
            "project_type": "startup_mvp",
            "budget_constraint": "medium",
            "traffic_pattern": "medium",
            "team_skill_level": "intermediate",
            "latency_sensitivity": "medium",
            "operational_preference": "fully_managed",
            "growth_expectation": "rapid_growth"
        })
        
        # Submit the form
        submit_button = self.driver.find_element(By.ID, "analyze-btn")
        submit_button.click()
        
        # Wait for results to appear
        WebDriverWait(self.driver, 15).until(
            EC.visibility_of_element_located((By.ID, "success-state"))
        )
        
        # Verify results are displayed
        self._verify_results_displayed()
        
        # Verify option cards are rendered
        self._verify_option_cards()
        
        # Verify comparison table is rendered
        self._verify_comparison_table()
        
        # Test option card expansion
        self._test_option_expansion()

    def test_input_validation_workflow(self):
        """
        Test input validation and error handling workflow.
        
        **Validates: Requirements 3.3**
        """
        # Navigate to the application
        self.driver.get(self.frontend_url)
        
        # Wait for page to load
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.ID, "decision-form"))
        )
        
        # Try to submit empty form
        submit_button = self.driver.find_element(By.ID, "analyze-btn")
        assert submit_button.is_enabled() == False, "Submit button should be disabled for empty form"
        
        # Fill partial form
        self._fill_decision_form({
            "decision_domain": "compute",
            "project_type": "startup_mvp"
            # Leave other fields empty
        })
        
        # Submit button should still be disabled
        assert submit_button.is_enabled() == False, "Submit button should be disabled for incomplete form"
        
        # Fill incompatible combination
        self._fill_decision_form({
            "decision_domain": "compute",
            "project_type": "enterprise_system",
            "budget_constraint": "free_tier_only",
            "traffic_pattern": "high",
            "team_skill_level": "beginner",
            "latency_sensitivity": "high",
            "operational_preference": "full_control_required",
            "growth_expectation": "rapid_growth"
        })
        
        # Check for constraint warnings
        try:
            WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.CLASS_NAME, "constraint-warnings"))
            )
            warnings_displayed = True
        except TimeoutException:
            warnings_displayed = False
        
        assert warnings_displayed, "Constraint warnings should be displayed for incompatible combinations"

    def test_api_error_handling_workflow(self):
        """
        Test error handling when backend is unavailable.
        
        **Validates: Requirements 8.1, 3.3**
        """
        # Stop backend server temporarily
        if self.backend_process:
            self.backend_process.terminate()
            self.backend_process.wait()
        
        # Navigate to the application
        self.driver.get(self.frontend_url)
        
        # Wait for page to load
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.ID, "decision-form"))
        )
        
        # Fill out valid form
        self._fill_decision_form({
            "decision_domain": "compute",
            "project_type": "startup_mvp",
            "budget_constraint": "medium",
            "traffic_pattern": "medium",
            "team_skill_level": "intermediate",
            "latency_sensitivity": "medium",
            "operational_preference": "fully_managed",
            "growth_expectation": "rapid_growth"
        })
        
        # Submit the form
        submit_button = self.driver.find_element(By.ID, "analyze-btn")
        submit_button.click()
        
        # Wait for error state to appear
        WebDriverWait(self.driver, 15).until(
            EC.visibility_of_element_located((By.ID, "error-state"))
        )
        
        # Verify error message is displayed
        error_message = self.driver.find_element(By.ID, "error-message")
        assert error_message.text, "Error message should be displayed"
        
        # Verify retry button is present
        retry_button = self.driver.find_element(By.ID, "retry-btn")
        assert retry_button.is_displayed(), "Retry button should be displayed"
        
        # Restart backend server for other tests
        self._start_backend_server()
        self._wait_for_servers()

    def test_api_contract_validation(self):
        """
        Test API contract between frontend and backend.
        
        **Validates: Requirements 8.1, 8.2**
        """
        # Test health endpoint
        response = requests.get(f"{self.backend_url}/api/health")
        assert response.status_code == 200
        health_data = response.json()
        assert "status" in health_data
        assert "service" in health_data
        
        # Test domains endpoint
        response = requests.get(f"{self.backend_url}/api/domains")
        assert response.status_code == 200
        domains_data = response.json()
        assert "domains" in domains_data
        assert isinstance(domains_data["domains"], list)
        
        # Test analyze endpoint with valid data
        valid_input = {
            "decision_domain": "compute",
            "project_type": "startup_mvp",
            "budget_constraint": "medium",
            "traffic_pattern": "medium",
            "team_skill_level": "intermediate",
            "latency_sensitivity": "medium",
            "operational_preference": "fully_managed",
            "growth_expectation": "rapid_growth"
        }
        
        response = requests.post(
            f"{self.backend_url}/api/analyze",
            json=valid_input,
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 200
        
        # Validate response structure
        analysis_data = response.json()
        self._validate_analysis_response_structure(analysis_data)
        
        # Test analyze endpoint with invalid data
        invalid_input = {"invalid_field": "invalid_value"}
        
        response = requests.post(
            f"{self.backend_url}/api/analyze",
            json=invalid_input,
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 400
        error_data = response.json()
        assert "error" in error_data

    def test_responsive_design_workflow(self):
        """
        Test responsive design across different screen sizes.
        
        **Validates: Requirements 7.4, 7.5**
        """
        # Test desktop size
        self.driver.set_window_size(1920, 1080)
        self.driver.get(self.frontend_url)
        
        # Verify layout elements are visible
        form = self.driver.find_element(By.ID, "decision-form")
        assert form.is_displayed()
        
        # Test tablet size
        self.driver.set_window_size(768, 1024)
        self.driver.refresh()
        
        # Verify form is still usable
        form = self.driver.find_element(By.ID, "decision-form")
        assert form.is_displayed()
        
        # Test mobile size
        self.driver.set_window_size(375, 667)
        self.driver.refresh()
        
        # Verify form is still usable
        form = self.driver.find_element(By.ID, "decision-form")
        assert form.is_displayed()
        
        # Reset to desktop size
        self.driver.set_window_size(1920, 1080)

    def _fill_decision_form(self, inputs):
        """Fill the decision form with provided inputs."""
        for field_name, value in inputs.items():
            if value:  # Only fill non-empty values
                select_element = Select(self.driver.find_element(By.NAME, field_name))
                select_element.select_by_value(value)

    def _verify_results_displayed(self):
        """Verify that results section is properly displayed."""
        results_section = self.driver.find_element(By.ID, "results-section")
        assert results_section.is_displayed(), "Results section should be visible"
        
        success_state = self.driver.find_element(By.ID, "success-state")
        assert success_state.is_displayed(), "Success state should be visible"

    def _verify_option_cards(self):
        """Verify that option cards are rendered correctly."""
        options_container = self.driver.find_element(By.ID, "options-container")
        assert options_container.is_displayed(), "Options container should be visible"
        
        option_cards = self.driver.find_elements(By.CLASS_NAME, "option-card")
        assert len(option_cards) >= 2, "Should have at least 2 option cards"
        assert len(option_cards) <= 4, "Should have at most 4 option cards"
        
        # Verify each card has required elements
        for card in option_cards:
            title = card.find_element(By.CLASS_NAME, "option-title")
            assert title.text, "Option card should have a title"

    def _verify_comparison_table(self):
        """Verify that comparison table is rendered correctly."""
        comparison_container = self.driver.find_element(By.ID, "comparison-container")
        assert comparison_container.is_displayed(), "Comparison container should be visible"
        
        try:
            comparison_table = comparison_container.find_element(By.CLASS_NAME, "comparison-table")
            assert comparison_table.is_displayed(), "Comparison table should be visible"
            
            # Verify table has headers and rows
            headers = comparison_table.find_elements(By.TAG_NAME, "th")
            assert len(headers) >= 3, "Should have at least 3 columns (dimension + 2 services)"
            
            rows = comparison_table.find_elements(By.TAG_NAME, "tr")
            assert len(rows) >= 2, "Should have at least header row and one data row"
            
        except:
            # Check for single option or no comparison message
            single_option = comparison_container.find_element(By.CLASS_NAME, "single-option")
            assert single_option.is_displayed(), "Should show single option message if only one option"

    def _test_option_expansion(self):
        """Test option card expand/collapse functionality."""
        option_cards = self.driver.find_elements(By.CLASS_NAME, "option-card")
        
        if option_cards:
            first_card = option_cards[0]
            
            # Check initial state (should be collapsed)
            assert "expanded" not in first_card.get_attribute("class"), "Card should start collapsed"
            
            # Click to expand
            header = first_card.find_element(By.CLASS_NAME, "option-header")
            header.click()
            
            # Wait for expansion animation
            time.sleep(0.5)
            
            # Check expanded state
            assert "expanded" in first_card.get_attribute("class"), "Card should be expanded after click"
            
            # Click to collapse
            header.click()
            
            # Wait for collapse animation
            time.sleep(0.5)
            
            # Check collapsed state
            assert "expanded" not in first_card.get_attribute("class"), "Card should be collapsed after second click"

    def _validate_analysis_response_structure(self, response):
        """Validate the structure of analysis response."""
        # Check required top-level fields
        required_fields = ["request_id", "options", "comparison_matrix", "steering_summary", "documentation_sources"]
        for field in required_fields:
            assert field in response, f"Response missing required field: {field}"
        
        # Validate options structure
        assert isinstance(response["options"], list), "Options should be a list"
        assert 2 <= len(response["options"]) <= 4, "Should have 2-4 options"
        
        for option in response["options"]:
            assert "service" in option, "Option should have service field"
            assert "suitability_score" in option, "Option should have suitability_score field"
            assert "cost_breakdown" in option, "Option should have cost_breakdown field"
        
        # Validate comparison matrix structure
        comparison_matrix = response["comparison_matrix"]
        assert "dimensions" in comparison_matrix, "Comparison matrix should have dimensions"
        assert "service_names" in comparison_matrix, "Comparison matrix should have service_names"
        
        # Validate steering summary structure
        steering_summary = response["steering_summary"]
        assert isinstance(steering_summary, dict), "Steering summary should be a dictionary"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])