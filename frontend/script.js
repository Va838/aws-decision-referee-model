/**
 * AWS Decision Referee Frontend JavaScript
 * Handles user interactions and API communication
 */

/**
 * InputController class for dropdown management system
 */
class InputController {
    constructor() {
        this.form = document.getElementById('decision-form');
        this.dropdowns = this.form.querySelectorAll('select');
        this.requiredFields = [
            'decision_domain', 'project_type', 'budget_constraint',
            'traffic_pattern', 'team_skill_level', 'latency_sensitivity',
            'operational_preference', 'growth_expectation'
        ];
        
        this.initializeDropdownListeners();
    }

    initializeDropdownListeners() {
        this.dropdowns.forEach(dropdown => {
            dropdown.addEventListener('change', (e) => this.handleDropdownChange(e));
            dropdown.addEventListener('focus', (e) => this.handleDropdownFocus(e));
            dropdown.addEventListener('blur', (e) => this.handleDropdownBlur(e));
        });
    }

    handleDropdownChange(event) {
        const dropdown = event.target;
        this.validateDropdown(dropdown);
        this.checkConstraintCompatibility();
        this.updateFormState();
    }

    handleDropdownFocus(event) {
        const dropdown = event.target;
        dropdown.parentElement.classList.add('focused');
    }

    handleDropdownBlur(event) {
        const dropdown = event.target;
        dropdown.parentElement.classList.remove('focused');
        this.validateDropdown(dropdown);
    }

    validateDropdown(dropdown) {
        const isValid = dropdown.value && dropdown.value.trim() !== '';
        const inputGroup = dropdown.parentElement;
        
        if (isValid) {
            inputGroup.classList.remove('invalid');
            inputGroup.classList.add('valid');
        } else {
            inputGroup.classList.remove('valid');
            if (dropdown.hasAttribute('data-touched')) {
                inputGroup.classList.add('invalid');
            }
        }
        
        dropdown.setAttribute('data-touched', 'true');
        return isValid;
    }

    validateAllInputs() {
        const formData = new FormData(this.form);
        const inputs = Object.fromEntries(formData.entries());
        
        let allValid = true;
        const validationErrors = [];

        this.requiredFields.forEach(fieldName => {
            const dropdown = this.form.querySelector(`[name="${fieldName}"]`);
            const isValid = inputs[fieldName] && inputs[fieldName].trim() !== '';
            
            if (!isValid) {
                allValid = false;
                const label = dropdown.parentElement.querySelector('label').textContent;
                validationErrors.push(`${label} is required`);
                this.validateDropdown(dropdown);
            }
        });

        return {
            isValid: allValid,
            errors: validationErrors,
            inputs: inputs
        };
    }

    checkConstraintCompatibility() {
        const formData = new FormData(this.form);
        const inputs = Object.fromEntries(formData.entries());
        
        const incompatibilities = this.getIncompatibleCombinations(inputs);
        
        if (incompatibilities.length > 0) {
            this.showConstraintWarnings(incompatibilities);
        } else {
            this.clearConstraintWarnings();
        }
    }

    getIncompatibleCombinations(inputs) {
        const incompatibilities = [];

        if (inputs.budget_constraint === 'free_tier_only' && 
            inputs.project_type === 'enterprise_system') {
            incompatibilities.push({
                fields: ['budget_constraint', 'project_type'],
                message: 'Free tier budget may not be suitable for enterprise systems'
            });
        }

        if (inputs.team_skill_level === 'beginner' && 
            inputs.operational_preference === 'full_control_required') {
            incompatibilities.push({
                fields: ['team_skill_level', 'operational_preference'],
                message: 'Beginner teams typically benefit from fully managed services'
            });
        }

        if ((inputs.traffic_pattern === 'high' || inputs.traffic_pattern === 'global') && 
            inputs.budget_constraint === 'free_tier_only') {
            incompatibilities.push({
                fields: ['traffic_pattern', 'budget_constraint'],
                message: 'High traffic patterns typically exceed free tier limits'
            });
        }

        if (inputs.project_type === 'ai_ml_workload' && 
            inputs.budget_constraint === 'low') {
            incompatibilities.push({
                fields: ['project_type', 'budget_constraint'],
                message: 'AI/ML workloads often require significant compute resources'
            });
        }

        return incompatibilities;
    }

    showConstraintWarnings(incompatibilities) {
        this.clearConstraintWarnings();
        
        const warningContainer = document.createElement('div');
        warningContainer.className = 'constraint-warnings';
        warningContainer.innerHTML = `
            <div class="warning-header">
                <span class="warning-icon">⚠️</span>
                <strong>Constraint Compatibility Warnings</strong>
            </div>
            <ul class="warning-list">
                ${incompatibilities.map(inc => `
                    <li class="warning-item">${inc.message}</li>
                `).join('')}
            </ul>
        `;
        
        this.form.insertBefore(warningContainer, this.form.querySelector('button'));
    }

    clearConstraintWarnings() {
        const existingWarnings = this.form.querySelector('.constraint-warnings');
        if (existingWarnings) {
            existingWarnings.remove();
        }
    }

    updateFormState() {
        const validation = this.validateAllInputs();
        const submitButton = this.form.querySelector('button[type="submit"]');
        
        if (validation.isValid) {
            submitButton.disabled = false;
            submitButton.textContent = 'Analyze Options';
        } else {
            submitButton.disabled = true;
            const missingCount = validation.errors.length;
            submitButton.textContent = `Complete ${missingCount} more field${missingCount > 1 ? 's' : ''}`;
        }
    }

    resetForm() {
        this.form.reset();
        
        this.dropdowns.forEach(dropdown => {
            const inputGroup = dropdown.parentElement;
            inputGroup.classList.remove('valid', 'invalid', 'focused');
            dropdown.removeAttribute('data-touched');
        });
        
        this.clearConstraintWarnings();
        this.updateFormState();
    }

    getInputs() {
        const validation = this.validateAllInputs();
        return validation.isValid ? validation.inputs : null;
    }
}

/**
 * OptionCardRenderer class for rendering AWS service options
 */
class OptionCardRenderer {
    constructor() {
        this.expandedCards = new Set();
    }

    renderOption(option, index) {
        const cardId = `option-${index}`;
        const isExpanded = this.expandedCards.has(cardId);
        
        return `
            <div class="option-card ${isExpanded ? 'expanded' : ''}" id="${cardId}">
                <div class="option-header" onclick="window.awsApp.optionRenderer.toggleDetails('${cardId}')">
                    <h3 class="option-title">${this.escapeHtml(option.service?.name || 'AWS Service')}</h3>
                    <span class="expand-icon">${isExpanded ? '▲' : '▼'}</span>
                </div>
                <div class="option-content">
                    ${this.renderOptionContent(option)}
                </div>
            </div>
        `;
    }

    renderOptionContent(option) {
        return `
            ${this.renderDescriptionSection(option)}
            ${this.renderAdvantagesSection(option)}
            ${this.renderLimitationsSection(option)}
            ${this.renderCostSection(option)}
            ${this.renderCommonMistakesSection(option)}
            ${this.renderAntiPatternsSection(option)}
        `;
    }

    renderDescriptionSection(option) {
        const service = option.service || {};
        
        return `
            <div class="option-section description-section">
                <h4>How It Works</h4>
                <div class="description-levels">
                    <div class="description-level beginner">
                        <h5>Beginner Explanation</h5>
                        <p>${this.escapeHtml(service.description_beginner || 'Beginner-friendly explanation not available.')}</p>
                    </div>
                    <div class="description-level advanced">
                        <h5>Advanced Details</h5>
                        <p>${this.escapeHtml(service.description_advanced || 'Advanced technical details not available.')}</p>
                    </div>
                </div>
            </div>
        `;
    }

    renderAdvantagesSection(option) {
        const advantages = option.service?.advantages || [];
        
        if (advantages.length === 0) {
            return `
                <div class="option-section advantages-section">
                    <h4>Advantages</h4>
                    <p class="no-data">Advantages information not available from AWS documentation.</p>
                </div>
            `;
        }

        return `
            <div class="option-section advantages-section">
                <h4>Advantages</h4>
                <ul class="advantages-list">
                    ${advantages.map(advantage => `
                        <li class="advantage-item">${this.escapeHtml(advantage)}</li>
                    `).join('')}
                </ul>
            </div>
        `;
    }

    renderLimitationsSection(option) {
        const limitations = option.service?.limitations || [];
        
        if (limitations.length === 0) {
            return `
                <div class="option-section limitations-section">
                    <h4>Limitations</h4>
                    <p class="no-data">AWS documentation does not explicitly define limitations for this service.</p>
                </div>
            `;
        }

        return `
            <div class="option-section limitations-section">
                <h4>Limitations</h4>
                <ul class="limitations-list">
                    ${limitations.map(limitation => `
                        <li class="limitation-item">${this.escapeHtml(limitation)}</li>
                    `).join('')}
                </ul>
            </div>
        `;
    }

    renderCostSection(option) {
        const costBreakdown = option.cost_breakdown || {};
        const hiddenCosts = option.hidden_costs || [];
        
        return `
            <div class="option-section cost-section">
                <h4>Cost Analysis</h4>
                ${this.renderCostBreakdown(costBreakdown)}
                ${this.renderHiddenCosts(hiddenCosts)}
            </div>
        `;
    }

    renderCostBreakdown(costBreakdown) {
        if (!costBreakdown || Object.keys(costBreakdown).length === 0) {
            return `
                <div class="cost-breakdown">
                    <p class="no-data">Cost breakdown information not available from AWS pricing pages.</p>
                </div>
            `;
        }

        return `
            <div class="cost-breakdown">
                <h5>Cost Model</h5>
                <div class="cost-details">
                    ${costBreakdown.model ? `
                        <div class="cost-item">
                            <span class="cost-label">Pricing Model:</span>
                            <span class="cost-value">${this.escapeHtml(costBreakdown.model)}</span>
                        </div>
                    ` : ''}
                    ${costBreakdown.base_cost ? `
                        <div class="cost-item">
                            <span class="cost-label">Base Cost:</span>
                            <span class="cost-value">${this.escapeHtml(costBreakdown.base_cost)}</span>
                        </div>
                    ` : ''}
                    ${costBreakdown.variable_costs ? `
                        <div class="cost-item">
                            <span class="cost-label">Variable Costs:</span>
                            <span class="cost-value">${this.escapeHtml(costBreakdown.variable_costs)}</span>
                        </div>
                    ` : ''}
                    ${costBreakdown.free_tier ? `
                        <div class="cost-item free-tier">
                            <span class="cost-label">Free Tier:</span>
                            <span class="cost-value">${this.escapeHtml(costBreakdown.free_tier)}</span>
                        </div>
                    ` : ''}
                </div>
            </div>
        `;
    }

    renderHiddenCosts(hiddenCosts) {
        if (!hiddenCosts || hiddenCosts.length === 0) {
            return `
                <div class="hidden-costs">
                    <h5>Hidden Costs</h5>
                    <p class="no-data">No commonly missed costs identified in AWS pricing documentation.</p>
                </div>
            `;
        }

        return `
            <div class="hidden-costs">
                <h5>Hidden or Commonly Missed Costs</h5>
                <ul class="hidden-costs-list">
                    ${hiddenCosts.map(cost => `
                        <li class="hidden-cost-item">${this.escapeHtml(cost)}</li>
                    `).join('')}
                </ul>
            </div>
        `;
    }

    renderCommonMistakesSection(option) {
        const commonMistakes = option.common_mistakes || [];
        
        if (commonMistakes.length === 0) {
            return `
                <div class="option-section mistakes-section">
                    <h4>Common Beginner Mistakes</h4>
                    <p class="no-data">Common mistakes information not available from AWS best practices documentation.</p>
                </div>
            `;
        }

        return `
            <div class="option-section mistakes-section">
                <h4>Common Beginner Mistakes</h4>
                <ul class="mistakes-list">
                    ${commonMistakes.map(mistake => `
                        <li class="mistake-item">${this.escapeHtml(mistake)}</li>
                    `).join('')}
                </ul>
            </div>
        `;
    }

    renderAntiPatternsSection(option) {
        const antiPatterns = option.when_not_to_use || [];
        
        if (antiPatterns.length === 0) {
            return `
                <div class="option-section antipatterns-section">
                    <h4>When Not to Use</h4>
                    <p class="no-data">Anti-pattern guidance not available from AWS documentation.</p>
                </div>
            `;
        }

        return `
            <div class="option-section antipatterns-section">
                <h4>When Not to Use</h4>
                <ul class="antipatterns-list">
                    ${antiPatterns.map(pattern => `
                        <li class="antipattern-item">${this.escapeHtml(pattern)}</li>
                    `).join('')}
                </ul>
            </div>
        `;
    }

    toggleDetails(cardId) {
        const card = document.getElementById(cardId);
        if (!card) return;

        const isExpanded = card.classList.contains('expanded');
        
        if (isExpanded) {
            card.classList.remove('expanded');
            this.expandedCards.delete(cardId);
        } else {
            card.classList.add('expanded');
            this.expandedCards.add(cardId);
        }

        const expandIcon = card.querySelector('.expand-icon');
        if (expandIcon) {
            expandIcon.textContent = isExpanded ? '▼' : '▲';
        }

        if (!isExpanded) {
            setTimeout(() => {
                card.scrollIntoView({ 
                    behavior: 'smooth', 
                    block: 'nearest' 
                });
            }, 100);
        }
    }

    renderAllOptions(options) {
        if (!options || options.length === 0) {
            return '<div class="no-options">No AWS service options available for the selected criteria.</div>';
        }

        return options.map((option, index) => this.renderOption(option, index)).join('');
    }

    escapeHtml(text) {
        if (typeof text !== 'string') return '';
        
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    resetExpandedState() {
        this.expandedCards.clear();
    }
}
/**
 * ComparisonTableGenerator class for rendering side-by-side comparisons
 */
class ComparisonTableGenerator {
    constructor() {
        this.comparisonDimensions = [
            'Cost Model',
            'Scalability', 
            'Operational Complexity',
            'Performance Characteristics',
            'Reliability Model',
            'Skill Requirement'
        ];
    }

    generateTable(options) {
        if (!options || options.length === 0) {
            return '<div class="no-comparison">No options available for comparison.</div>';
        }

        if (options.length === 1) {
            return '<div class="single-option">Only one option available - comparison requires multiple options.</div>';
        }

        const comparisonMatrix = this.buildComparisonMatrix(options);
        return this.renderComparisonTable(comparisonMatrix);
    }

    buildComparisonMatrix(options) {
        const matrix = {
            headers: ['Dimension', ...options.map(opt => opt.service?.name || 'AWS Service')],
            rows: []
        };

        this.comparisonDimensions.forEach(dimension => {
            const row = {
                dimension: dimension,
                values: options.map(option => this.extractDimensionValue(option, dimension)),
                hasVariation: false
            };
            
            row.hasVariation = this.hasSignificantVariation(row.values);
            matrix.rows.push(row);
        });

        return matrix;
    }

    extractDimensionValue(option, dimension) {
        const service = option.service || {};
        const costBreakdown = option.cost_breakdown || {};
        
        switch (dimension) {
            case 'Cost Model':
                return costBreakdown.model || 'AWS documentation does not explicitly define this';
                
            case 'Scalability':
                return this.extractFromAdvantagesOrLimitations(option, ['scalab', 'scale', 'elastic']) ||
                       'AWS documentation does not explicitly define this';
                       
            case 'Operational Complexity':
                return this.mapSkillToComplexity(option.suitability_score) ||
                       'AWS documentation does not explicitly define this';
                       
            case 'Performance Characteristics':
                return this.extractFromAdvantagesOrLimitations(option, ['performance', 'latency', 'throughput', 'speed']) ||
                       'AWS documentation does not explicitly define this';
                       
            case 'Reliability Model':
                return this.extractFromAdvantagesOrLimitations(option, ['reliability', 'availability', 'durability', 'fault']) ||
                       'AWS documentation does not explicitly define this';
                       
            case 'Skill Requirement':
                return service.complexity_rating ? 
                       this.mapComplexityToSkill(service.complexity_rating) :
                       'AWS documentation does not explicitly define this';
                       
            default:
                return 'AWS documentation does not explicitly define this';
        }
    }

    extractFromAdvantagesOrLimitations(option, keywords) {
        const service = option.service || {};
        const advantages = service.advantages || [];
        const limitations = service.limitations || [];
        
        for (const advantage of advantages) {
            for (const keyword of keywords) {
                if (advantage.toLowerCase().includes(keyword.toLowerCase())) {
                    return this.truncateText(advantage, 100);
                }
            }
        }
        
        for (const limitation of limitations) {
            for (const keyword of keywords) {
                if (limitation.toLowerCase().includes(keyword.toLowerCase())) {
                    return this.truncateText(limitation, 100);
                }
            }
        }
        
        return null;
    }

    mapSkillToComplexity(suitabilityScore) {
        if (typeof suitabilityScore !== 'number') return null;
        
        if (suitabilityScore >= 0.8) return 'Low - Fully managed service';
        if (suitabilityScore >= 0.6) return 'Medium - Some configuration required';
        if (suitabilityScore >= 0.4) return 'High - Significant setup and management';
        return 'Very High - Expert-level configuration';
    }

    mapComplexityToSkill(complexityRating) {
        if (typeof complexityRating !== 'number') return null;
        
        if (complexityRating <= 2) return 'Beginner - Easy to get started';
        if (complexityRating <= 4) return 'Intermediate - Some AWS experience helpful';
        return 'Advanced - Requires deep AWS knowledge';
    }

    hasSignificantVariation(values) {
        const uniqueValues = [...new Set(values.map(v => v.toLowerCase().trim()))];
        return uniqueValues.length > 1 && 
               !uniqueValues.every(v => v.includes('aws documentation does not explicitly define'));
    }

    renderComparisonTable(matrix) {
        return `
            <div class="comparison-table-container">
                <table class="comparison-table">
                    <thead>
                        <tr>
                            ${matrix.headers.map(header => `
                                <th class="comparison-header">${this.escapeHtml(header)}</th>
                            `).join('')}
                        </tr>
                    </thead>
                    <tbody>
                        ${matrix.rows.map(row => this.renderTableRow(row)).join('')}
                    </tbody>
                </table>
                ${this.renderComparisonLegend()}
            </div>
        `;
    }

    renderTableRow(row) {
        const rowClass = row.hasVariation ? 'has-variation' : 'no-variation';
        
        return `
            <tr class="comparison-row ${rowClass}">
                <td class="dimension-cell">
                    <strong>${this.escapeHtml(row.dimension)}</strong>
                    ${row.hasVariation ? '<span class="variation-indicator">📊</span>' : ''}
                </td>
                ${row.values.map((value, index) => `
                    <td class="value-cell ${this.getValueClass(value)}">
                        ${this.formatComparisonValue(value)}
                    </td>
                `).join('')}
            </tr>
        `;
    }

    getValueClass(value) {
        if (value.toLowerCase().includes('aws documentation does not explicitly define')) {
            return 'undefined-value';
        }
        if (value.toLowerCase().includes('low') || value.toLowerCase().includes('beginner')) {
            return 'low-complexity';
        }
        if (value.toLowerCase().includes('high') || value.toLowerCase().includes('advanced')) {
            return 'high-complexity';
        }
        return 'standard-value';
    }

    formatComparisonValue(value) {
        if (value.toLowerCase().includes('aws documentation does not explicitly define')) {
            return '<em class="undefined-text">AWS documentation does not explicitly define this</em>';
        }
        
        return this.escapeHtml(this.truncateText(value, 150));
    }

    renderComparisonLegend() {
        return `
            <div class="comparison-legend">
                <h4>Comparison Legend</h4>
                <div class="legend-items">
                    <div class="legend-item">
                        <span class="legend-icon">📊</span>
                        <span class="legend-text">Significant differences between options</span>
                    </div>
                    <div class="legend-item">
                        <span class="legend-color low-complexity"></span>
                        <span class="legend-text">Lower complexity/skill requirement</span>
                    </div>
                    <div class="legend-item">
                        <span class="legend-color high-complexity"></span>
                        <span class="legend-text">Higher complexity/skill requirement</span>
                    </div>
                    <div class="legend-item">
                        <span class="legend-color undefined-value"></span>
                        <span class="legend-text">Information not available in AWS documentation</span>
                    </div>
                </div>
                <p class="legend-note">
                    <strong>Note:</strong> All information is sourced from official AWS documentation. 
                    This comparison maintains neutrality and does not declare winners.
                </p>
            </div>
        `;
    }

    highlightDifferences(tableElement) {
        if (!tableElement) return;
        
        const rows = tableElement.querySelectorAll('.comparison-row.has-variation');
        rows.forEach(row => {
            row.classList.add('highlighted-row');
            
            setTimeout(() => {
                row.classList.add('difference-highlight');
            }, 100);
        });
    }

    truncateText(text, maxLength) {
        if (!text || text.length <= maxLength) return text;
        return text.substring(0, maxLength).trim() + '...';
    }

    escapeHtml(text) {
        if (typeof text !== 'string') return '';
        
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    exportComparison(matrix, format = 'csv') {
        if (format === 'csv') {
            return this.exportToCSV(matrix);
        }
        return null;
    }

    exportToCSV(matrix) {
        const csvRows = [];
        
        csvRows.push(matrix.headers.map(h => `"${h}"`).join(','));
        
        matrix.rows.forEach(row => {
            const csvRow = [
                `"${row.dimension}"`,
                ...row.values.map(v => `"${v.replace(/"/g, '""')}"`)
            ];
            csvRows.push(csvRow.join(','));
        });
        
        return csvRows.join('\n');
    }
}
class AWSDecisionReferee {
    constructor() {
        // Use environment-based API URL - works for both local and deployed
        this.apiBaseUrl = window.location.hostname === 'localhost' 
            ? 'http://localhost:5000/api'
            : `${window.location.protocol}//${window.location.host}/api`;
        this.form = document.getElementById('decision-form');
        this.resultsSection = document.getElementById('results-section');
        this.optionsContainer = document.getElementById('options-container');
        this.comparisonContainer = document.getElementById('comparison-container');
        this.steeringContainer = document.getElementById('steering-container');
        
        this.inputController = new InputController();
        this.optionRenderer = new OptionCardRenderer();
        this.comparisonGenerator = new ComparisonTableGenerator();
        
        this.initializeEventListeners();
    }

    initializeEventListeners() {
        this.form.addEventListener('submit', (e) => this.handleFormSubmit(e));
    }

    async handleFormSubmit(event) {
        event.preventDefault();
        
        const validation = this.inputController.validateAllInputs();
        
        if (!validation.isValid) {
            this.showError('Please fill in all required fields: ' + validation.errors.join(', '));
            return;
        }

        try {
            this.showLoading();
            const response = await this.analyzeDecision(validation.inputs);
            this.displayResults(response);
        } catch (error) {
            // Handle different types of errors
            if (error.name === 'TypeError' || error.message.includes('fetch')) {
                this.handleNetworkError(error);
            } else {
                this.showError('Failed to analyze decision. Please try again.');
            }
            console.error('Analysis error:', error);
        }
    }

    async analyzeDecision(inputs) {
        const response = await fetch(`${this.apiBaseUrl}/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(inputs)
        });

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
        }

        return await response.json();
    }

    /**
     * Fetch available decision domains from API
     */
    async fetchDomains() {
        try {
            const response = await fetch(`${this.apiBaseUrl}/domains`);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('Failed to fetch domains:', error);
            return null;
        }
    }

    /**
     * Check API health status
     */
    async checkApiHealth() {
        try {
            const response = await fetch(`${this.apiBaseUrl}/health`);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const healthData = await response.json();
            return healthData.status === 'healthy';
        } catch (error) {
            console.error('API health check failed:', error);
            return false;
        }
    }

    showLoading() {
        this.resultsSection.style.display = 'block';
        
        // Show loading state in results section
        document.getElementById('loading-state').style.display = 'block';
        document.getElementById('error-state').style.display = 'none';
        document.getElementById('success-state').style.display = 'none';
        
        // Clear containers
        this.optionsContainer.innerHTML = '';
        this.comparisonContainer.innerHTML = '';
        this.steeringContainer.innerHTML = '';
    }

    showError(message) {
        this.resultsSection.style.display = 'block';
        
        // Show error state in results section
        document.getElementById('loading-state').style.display = 'none';
        document.getElementById('error-state').style.display = 'block';
        document.getElementById('success-state').style.display = 'none';
        
        // Set error message
        document.getElementById('error-message').textContent = message;
        
        // Add retry functionality
        const retryBtn = document.getElementById('retry-btn');
        retryBtn.onclick = () => {
            const validation = this.inputController.validateAllInputs();
            if (validation.isValid) {
                this.handleFormSubmit({ preventDefault: () => {} });
            }
        };
        
        // Clear containers
        this.optionsContainer.innerHTML = '';
        this.comparisonContainer.innerHTML = '';
        this.steeringContainer.innerHTML = '';
    }

    displayResults(response) {
        this.optionRenderer.resetExpandedState();
        
        // Show success state
        document.getElementById('loading-state').style.display = 'none';
        document.getElementById('error-state').style.display = 'none';
        document.getElementById('success-state').style.display = 'block';
        
        // Parse and validate response
        if (!this.validateApiResponse(response)) {
            this.showError('Invalid response format from server. Please try again.');
            return;
        }
        
        if (response.options && response.options.length > 0) {
            // Render options using OptionCardRenderer
            this.optionsContainer.innerHTML = this.optionRenderer.renderAllOptions(response.options);
            
            // Generate comparison table using ComparisonTableGenerator
            const comparisonHtml = this.comparisonGenerator.generateTable(response.options);
            this.comparisonContainer.innerHTML = comparisonHtml;
            
            // Highlight differences after rendering
            setTimeout(() => {
                const tableElement = this.comparisonContainer.querySelector('.comparison-table');
                this.comparisonGenerator.highlightDifferences(tableElement);
            }, 100);
            
            // Render steering summary if available
            if (response.steering_summary) {
                this.renderSteeringSummary(response.steering_summary);
            } else {
                this.steeringContainer.innerHTML = '<div class="placeholder">Steering guidance not available for this analysis.</div>';
            }
        } else {
            this.optionsContainer.innerHTML = '<div class="no-options">No AWS service options available for the selected criteria.</div>';
            this.comparisonContainer.innerHTML = '';
            this.steeringContainer.innerHTML = '';
        }
    }

    /**
     * Validate API response structure
     */
    validateApiResponse(response) {
        if (!response || typeof response !== 'object') {
            return false;
        }
        
        // Check if options array exists and is valid
        if (!Array.isArray(response.options)) {
            return false;
        }
        
        // Validate each option structure
        for (const option of response.options) {
            if (!option || typeof option !== 'object') {
                return false;
            }
            
            // Check required fields exist (even if empty)
            if (!option.hasOwnProperty('service')) {
                return false;
            }
        }
        
        return true;
    }

    /**
     * Render steering summary section
     */
    renderSteeringSummary(steeringSummary) {
        if (!steeringSummary) {
            this.steeringContainer.innerHTML = '<div class="placeholder">No steering guidance available.</div>';
            return;
        }
        
        const steeringHtml = `
            <div class="steering-guidance">
                <h4>Decision Guidance</h4>
                <div class="steering-content">
                    ${this.escapeHtml(steeringSummary.guidance || 'No specific guidance available.')}
                </div>
                ${steeringSummary.principles ? `
                    <div class="decision-principles">
                        <h5>Decision-Making Principles</h5>
                        <ul>
                            ${steeringSummary.principles.map(principle => `
                                <li>${this.escapeHtml(principle)}</li>
                            `).join('')}
                        </ul>
                    </div>
                ` : ''}
            </div>
        `;
        
        this.steeringContainer.innerHTML = steeringHtml;
    }

    /**
     * Handle network connectivity issues
     */
    handleNetworkError(error) {
        console.error('Network error:', error);
        
        if (error.name === 'TypeError' && error.message.includes('fetch')) {
            this.showError('Unable to connect to the analysis service. Please check your internet connection and try again.');
        } else if (error.message.includes('timeout')) {
            this.showError('Request timed out. The service may be experiencing high load. Please try again.');
        } else {
            this.showError('Network error occurred. Please check your connection and try again.');
        }
    }

    /**
     * Initialize API connection and validate endpoints
     */
    async initializeApiConnection() {
        const isHealthy = await this.checkApiHealth();
        
        if (!isHealthy) {
            console.warn('API health check failed. Some features may not work properly.');
            return false;
        }
        
        // Optionally fetch and populate domains
        const domains = await this.fetchDomains();
        if (domains && domains.length > 0) {
            this.populateDomainsDropdown(domains);
        }
        
        return true;
    }

    /**
     * Populate domains dropdown with API data
     */
    populateDomainsDropdown(domains) {
        const domainSelect = document.getElementById('decision-domain');
        if (!domainSelect) return;
        
        // Clear existing options except the first placeholder
        const placeholder = domainSelect.querySelector('option[value=""]');
        domainSelect.innerHTML = '';
        if (placeholder) {
            domainSelect.appendChild(placeholder);
        }
        
        // Add domains from API
        domains.forEach(domain => {
            const option = document.createElement('option');
            option.value = domain.value || domain.name;
            option.textContent = domain.display_name || domain.name;
            domainSelect.appendChild(option);
        });
    }

    /**
     * Escape HTML to prevent XSS
     */
    escapeHtml(text) {
        if (typeof text !== 'string') return '';
        
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', async () => {
    window.awsApp = new AWSDecisionReferee();
    
    // Initialize API connection
    const apiConnected = await window.awsApp.initializeApiConnection();
    
    if (!apiConnected) {
        console.warn('Failed to establish API connection. Some features may be limited.');
    }
});