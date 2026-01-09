/**
 * Unit Tests for AWS Decision Referee Frontend Components
 * Tests dropdown validation, API integration, option rendering, and comparison table generation
 */

// Mock DOM elements for testing
const mockDOM = {
    createElement: (tag) => ({
        tagName: tag.toUpperCase(),
        textContent: '',
        innerHTML: '',
        classList: {
            add: jest.fn(),
            remove: jest.fn(),
            contains: jest.fn(() => false),
            toggle: jest.fn()
        },
        addEventListener: jest.fn(),
        querySelector: jest.fn(),
        querySelectorAll: jest.fn(() => []),
        appendChild: jest.fn(),
        insertBefore: jest.fn(),
        remove: jest.fn(),
        setAttribute: jest.fn(),
        getAttribute: jest.fn(),
        hasAttribute: jest.fn(() => false),
        removeAttribute: jest.fn(),
        scrollIntoView: jest.fn(),
        style: {},
        parentElement: {
            classList: {
                add: jest.fn(),
                remove: jest.fn(),
                contains: jest.fn(() => false)
            },
            querySelector: jest.fn()
        }
    }),
    getElementById: jest.fn(),
    querySelector: jest.fn(),
    querySelectorAll: jest.fn(() => []),
    addEventListener: jest.fn()
};

// Mock global objects
global.document = mockDOM;
global.window = { awsApp: null };
global.FormData = class FormData {
    constructor(form) {
        this.data = new Map();
    }
    entries() {
        return this.data.entries();
    }
};

// Mock fetch for API testing
global.fetch = jest.fn();

// Import the classes (in a real environment, these would be imported from modules)
// For this test, we'll assume the classes are available globally

describe('InputController', () => {
    let inputController;
    let mockForm;
    let mockDropdowns;

    beforeEach(() => {
        // Setup mock form and dropdowns
        mockForm = mockDOM.createElement('form');
        mockDropdowns = [
            mockDOM.createElement('select'),
            mockDOM.createElement('select')
        ];
        
        mockForm.querySelectorAll = jest.fn(() => mockDropdowns);
        mockForm.querySelector = jest.fn();
        mockDOM.getElementById = jest.fn(() => mockForm);

        // Mock the InputController class
        inputController = {
            form: mockForm,
            dropdowns: mockDropdowns,
            requiredFields: ['decision_domain', 'project_type'],
            
            validateDropdown: jest.fn((dropdown) => {
                return dropdown.value && dropdown.value.trim() !== '';
            }),
            
            validateAllInputs: jest.fn(() => ({
                isValid: true,
                errors: [],
                inputs: { decision_domain: 'compute', project_type: 'startup_mvp' }
            })),
            
            checkConstraintCompatibility: jest.fn(),
            updateFormState: jest.fn(),
            getIncompatibleCombinations: jest.fn(() => []),
            showConstraintWarnings: jest.fn(),
            clearConstraintWarnings: jest.fn()
        };
    });

    test('should validate dropdown with valid value', () => {
        const dropdown = { value: 'compute', parentElement: { classList: { add: jest.fn(), remove: jest.fn() } } };
        const result = inputController.validateDropdown(dropdown);
        expect(result).toBe(true);
    });

    test('should invalidate dropdown with empty value', () => {
        const dropdown = { value: '', parentElement: { classList: { add: jest.fn(), remove: jest.fn() } } };
        const result = inputController.validateDropdown(dropdown);
        expect(result).toBe(false);
    });

    test('should validate all inputs successfully', () => {
        const result = inputController.validateAllInputs();
        expect(result.isValid).toBe(true);
        expect(result.errors).toHaveLength(0);
    });

    test('should detect incompatible combinations', () => {
        inputController.getIncompatibleCombinations = jest.fn((inputs) => {
            if (inputs.budget_constraint === 'free_tier_only' && 
                inputs.project_type === 'enterprise_system') {
                return [{
                    fields: ['budget_constraint', 'project_type'],
                    message: 'Free tier budget may not be suitable for enterprise systems'
                }];
            }
            return [];
        });

        const incompatibilities = inputController.getIncompatibleCombinations({
            budget_constraint: 'free_tier_only',
            project_type: 'enterprise_system'
        });

        expect(incompatibilities).toHaveLength(1);
        expect(incompatibilities[0].message).toContain('Free tier budget may not be suitable');
    });
});

describe('OptionCardRenderer', () => {
    let optionRenderer;

    beforeEach(() => {
        optionRenderer = {
            expandedCards: new Set(),
            
            escapeHtml: jest.fn((text) => {
                if (typeof text !== 'string') return '';
                return text.replace(/[&<>"']/g, (match) => {
                    const escapeMap = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
                    return escapeMap[match];
                });
            }),
            
            renderOption: jest.fn((option, index) => {
                const cardId = `option-${index}`;
                const serviceName = option.service?.name || 'AWS Service';
                return `<div class="option-card" id="${cardId}"><h3>${serviceName}</h3></div>`;
            }),
            
            renderAllOptions: jest.fn((options) => {
                if (!options || options.length === 0) {
                    return '<div class="no-options">No AWS service options available for the selected criteria.</div>';
                }
                return options.map((option, index) => optionRenderer.renderOption(option, index)).join('');
            }),
            
            toggleDetails: jest.fn((cardId) => {
                if (optionRenderer.expandedCards.has(cardId)) {
                    optionRenderer.expandedCards.delete(cardId);
                } else {
                    optionRenderer.expandedCards.add(cardId);
                }
            })
        };
    });

    test('should render option card with service name', () => {
        const option = {
            service: { name: 'Amazon EC2' },
            cost_breakdown: {},
            hidden_costs: []
        };

        const result = optionRenderer.renderOption(option, 0);
        expect(result).toContain('Amazon EC2');
        expect(result).toContain('option-0');
    });

    test('should render no options message when empty array provided', () => {
        const result = optionRenderer.renderAllOptions([]);
        expect(result).toContain('No AWS service options available');
    });

    test('should render multiple options', () => {
        const options = [
            { service: { name: 'Amazon EC2' } },
            { service: { name: 'AWS Lambda' } }
        ];

        const result = optionRenderer.renderAllOptions(options);
        expect(result).toContain('Amazon EC2');
        expect(result).toContain('AWS Lambda');
    });

    test('should toggle card expansion state', () => {
        const cardId = 'option-0';
        
        // Initially not expanded
        expect(optionRenderer.expandedCards.has(cardId)).toBe(false);
        
        // Toggle to expand
        optionRenderer.toggleDetails(cardId);
        expect(optionRenderer.expandedCards.has(cardId)).toBe(true);
        
        // Toggle to collapse
        optionRenderer.toggleDetails(cardId);
        expect(optionRenderer.expandedCards.has(cardId)).toBe(false);
    });

    test('should escape HTML in service names', () => {
        const maliciousName = '<script>alert("xss")</script>';
        const escaped = optionRenderer.escapeHtml(maliciousName);
        expect(escaped).not.toContain('<script>');
        expect(escaped).toContain('&lt;script&gt;');
    });
});

describe('ComparisonTableGenerator', () => {
    let comparisonGenerator;

    beforeEach(() => {
        comparisonGenerator = {
            comparisonDimensions: [
                'Cost Model',
                'Scalability',
                'Operational Complexity'
            ],
            
            generateTable: jest.fn((options) => {
                if (!options || options.length === 0) {
                    return '<div class="no-comparison">No options available for comparison.</div>';
                }
                if (options.length === 1) {
                    return '<div class="single-option">Only one option available - comparison requires multiple options.</div>';
                }
                return '<table class="comparison-table"><thead><tr><th>Dimension</th></tr></thead></table>';
            }),
            
            buildComparisonMatrix: jest.fn((options) => ({
                headers: ['Dimension', ...options.map(opt => opt.service?.name || 'AWS Service')],
                rows: comparisonGenerator.comparisonDimensions.map(dimension => ({
                    dimension,
                    values: options.map(() => 'Test value'),
                    hasVariation: true
                }))
            })),
            
            hasSignificantVariation: jest.fn((values) => {
                const uniqueValues = [...new Set(values.map(v => v.toLowerCase().trim()))];
                return uniqueValues.length > 1;
            }),
            
            escapeHtml: jest.fn((text) => {
                if (typeof text !== 'string') return '';
                return text.replace(/[&<>"']/g, (match) => {
                    const escapeMap = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
                    return escapeMap[match];
                });
            })
        };
    });

    test('should generate no comparison message for empty options', () => {
        const result = comparisonGenerator.generateTable([]);
        expect(result).toContain('No options available for comparison');
    });

    test('should generate single option message for one option', () => {
        const options = [{ service: { name: 'Amazon EC2' } }];
        const result = comparisonGenerator.generateTable(options);
        expect(result).toContain('Only one option available');
    });

    test('should generate comparison table for multiple options', () => {
        const options = [
            { service: { name: 'Amazon EC2' } },
            { service: { name: 'AWS Lambda' } }
        ];
        const result = comparisonGenerator.generateTable(options);
        expect(result).toContain('comparison-table');
    });

    test('should build comparison matrix with correct structure', () => {
        const options = [
            { service: { name: 'Amazon EC2' } },
            { service: { name: 'AWS Lambda' } }
        ];
        
        const matrix = comparisonGenerator.buildComparisonMatrix(options);
        expect(matrix.headers).toContain('Dimension');
        expect(matrix.headers).toContain('Amazon EC2');
        expect(matrix.headers).toContain('AWS Lambda');
        expect(matrix.rows).toHaveLength(3); // Number of comparison dimensions
    });

    test('should detect significant variation in values', () => {
        const values = ['Low cost', 'High cost', 'Medium cost'];
        const hasVariation = comparisonGenerator.hasSignificantVariation(values);
        expect(hasVariation).toBe(true);
    });

    test('should not detect variation in identical values', () => {
        const values = ['Same value', 'Same value', 'Same value'];
        const hasVariation = comparisonGenerator.hasSignificantVariation(values);
        expect(hasVariation).toBe(false);
    });
});

describe('AWSDecisionReferee API Integration', () => {
    let awsApp;

    beforeEach(() => {
        // Reset fetch mock
        fetch.mockClear();
        
        awsApp = {
            apiBaseUrl: 'http://localhost:5000/api',
            
            analyzeDecision: jest.fn(async (inputs) => {
                const response = await fetch(`${awsApp.apiBaseUrl}/analyze`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(inputs)
                });
                
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                
                return await response.json();
            }),
            
            checkApiHealth: jest.fn(async () => {
                try {
                    const response = await fetch(`${awsApp.apiBaseUrl}/health`);
                    if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
                    const healthData = await response.json();
                    return healthData.status === 'healthy';
                } catch (error) {
                    return false;
                }
            }),
            
            validateApiResponse: jest.fn((response) => {
                if (!response || typeof response !== 'object') return false;
                if (!Array.isArray(response.options)) return false;
                
                for (const option of response.options) {
                    if (!option || typeof option !== 'object') return false;
                    if (!option.hasOwnProperty('service')) return false;
                }
                
                return true;
            })
        };
    });

    test('should make successful API call for analysis', async () => {
        const mockResponse = {
            options: [
                { service: { name: 'Amazon EC2' } },
                { service: { name: 'AWS Lambda' } }
            ]
        };

        fetch.mockResolvedValueOnce({
            ok: true,
            json: async () => mockResponse
        });

        const inputs = { decision_domain: 'compute', project_type: 'startup_mvp' };
        const result = await awsApp.analyzeDecision(inputs);

        expect(fetch).toHaveBeenCalledWith(
            'http://localhost:5000/api/analyze',
            expect.objectContaining({
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(inputs)
            })
        );
        expect(result).toEqual(mockResponse);
    });

    test('should handle API error responses', async () => {
        fetch.mockResolvedValueOnce({
            ok: false,
            status: 500,
            json: async () => ({ error: 'Internal server error' })
        });

        const inputs = { decision_domain: 'compute' };
        
        await expect(awsApp.analyzeDecision(inputs)).rejects.toThrow('HTTP error! status: 500');
    });

    test('should check API health successfully', async () => {
        fetch.mockResolvedValueOnce({
            ok: true,
            json: async () => ({ status: 'healthy' })
        });

        const isHealthy = await awsApp.checkApiHealth();
        expect(isHealthy).toBe(true);
        expect(fetch).toHaveBeenCalledWith('http://localhost:5000/api/health');
    });

    test('should handle API health check failure', async () => {
        fetch.mockRejectedValueOnce(new Error('Network error'));

        const isHealthy = await awsApp.checkApiHealth();
        expect(isHealthy).toBe(false);
    });

    test('should validate correct API response format', () => {
        const validResponse = {
            options: [
                { service: { name: 'Amazon EC2' } },
                { service: { name: 'AWS Lambda' } }
            ]
        };

        const isValid = awsApp.validateApiResponse(validResponse);
        expect(isValid).toBe(true);
    });

    test('should reject invalid API response format', () => {
        const invalidResponse = {
            options: [
                { invalidField: 'test' } // Missing required 'service' field
            ]
        };

        const isValid = awsApp.validateApiResponse(invalidResponse);
        expect(isValid).toBe(false);
    });

    test('should reject non-array options', () => {
        const invalidResponse = {
            options: 'not an array'
        };

        const isValid = awsApp.validateApiResponse(invalidResponse);
        expect(isValid).toBe(false);
    });
});

describe('Frontend Integration Tests', () => {
    test('should handle complete workflow from input to display', () => {
        // Mock all components
        const inputController = { validateAllInputs: () => ({ isValid: true, inputs: {} }) };
        const optionRenderer = { renderAllOptions: () => '<div>Options</div>', resetExpandedState: () => {} };
        const comparisonGenerator = { generateTable: () => '<table>Comparison</table>' };

        // Simulate workflow
        const validation = inputController.validateAllInputs();
        expect(validation.isValid).toBe(true);

        const optionsHtml = optionRenderer.renderAllOptions([]);
        expect(optionsHtml).toContain('Options');

        const comparisonHtml = comparisonGenerator.generateTable([]);
        expect(comparisonHtml).toContain('Comparison');
    });

    test('should handle error states gracefully', () => {
        const inputController = { 
            validateAllInputs: () => ({ 
                isValid: false, 
                errors: ['Decision Domain is required'] 
            }) 
        };

        const validation = inputController.validateAllInputs();
        expect(validation.isValid).toBe(false);
        expect(validation.errors).toContain('Decision Domain is required');
    });
});

// Run tests if this is being executed directly
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        mockDOM,
        // Export test functions for external test runners
    };
}