"""
MarketAI Suite - Production-Ready Backend
AI-Powered Sales & Marketing Platform
Built with Flask + Groq AI (LLaMA 3.3 70B)
"""

import os
import re
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from dotenv import load_dotenv
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from groq import Groq

# Load environment variables
load_dotenv()

# Initialize Flask application
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['JSON_SORT_KEYS'] = False  # Preserve JSON key order

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# User Class & Loader
class User(UserMixin):
    def __init__(self, id):
        self.id = id

@login_manager.user_loader
def load_user(user_id):
    return User(user_id)

# Auth Routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Simple env-based auth
        admin_user = os.getenv('ADMIN_USER', 'admin')
        admin_pass = os.getenv('ADMIN_PASSWORD', 'password')
        
        if username == admin_user and password == admin_pass:
            login_user(User(1))
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password')
            
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


# Request Logging Middleware
@app.before_request
def log_request_info():
    app.logger.debug('Headers: %s', request.headers)
    app.logger.debug('Body: %s', request.get_data())
    print(f"\n[REQUEST] {request.remote_addr} -> {request.method} {request.url}")

@app.after_request
def log_response_info(response):
    print(f"[RESPONSE] Status: {response.status} Size: {response.content_length}")
    return response

# Load Groq API configuration
GROQ_API_KEY = os.getenv('GROQ_API_KEY')
GROQ_MODEL = "llama-3.3-70b-versatile"


# ============================================
# GROQ AI CLIENT MANAGEMENT
# ============================================

def get_groq_client():
    """
    Initialize and return Groq client with validation
    Returns: Groq client instance or None if not configured
    """
    if not GROQ_API_KEY or GROQ_API_KEY == 'your_api_key_here':
        return None
    
    try:
        return Groq(api_key=GROQ_API_KEY)
    except Exception as e:
        app.logger.error(f"Failed to initialize Groq client: {e}")
        return None


def generate_ai_response(system_prompt, user_prompt, max_tokens=2500, temperature=0.7):
    """
    Centralized Groq API call handler
    
    Args:
        system_prompt: System context/role for the AI
        user_prompt: User's actual query
        max_tokens: Maximum response length
        temperature: Creativity level (0.0-1.0)
    
    Returns:
        dict: {'success': bool, 'content': str or 'error': str}
    """
    client = get_groq_client()
    
    if not client:
        return {
            'success': False,
            'error': 'Groq API key not configured. Please add GROQ_API_KEY to your .env file.'
        }
    
    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=temperature,
            max_tokens=max_tokens,
            top_p=0.9
        )
        
        content = response.choices[0].message.content.strip()
        
        return {
            'success': True,
            'content': content
        }
    
    except Exception as e:
        error_msg = str(e)
        app.logger.error(f"Groq API error: {error_msg}")
        
        # Handle specific error types
        if "rate_limit" in error_msg.lower():
            return {
                'success': False,
                'error': 'API rate limit exceeded. Please try again in a moment.'
            }
        elif "invalid" in error_msg.lower() and "key" in error_msg.lower():
            return {
                'success': False,
                'error': 'Invalid API key. Please check your Groq API credentials.'
            }
        else:
            return {
                'success': False,
                'error': f'AI service error: {error_msg}'
            }


# ============================================
# INPUT VALIDATION UTILITIES
# ============================================

def validate_input(data, required_fields):
    """
    Validate request data contains all required fields
    
    Args:
        data: Request JSON data
        required_fields: List of required field names
    
    Returns:
        tuple: (is_valid: bool, error_message: str or None)
    """
    if not data:
        return False, "No data provided"
    
    missing_fields = []
    empty_fields = []
    
    for field in required_fields:
        if field not in data:
            missing_fields.append(field)
        elif not data.get(field, '').strip():
            empty_fields.append(field)
    
    if missing_fields:
        return False, f"Missing required fields: {', '.join(missing_fields)}"
    
    if empty_fields:
        return False, f"Please fill in all required fields: {', '.join(empty_fields)}"
    
    return True, None


def sanitize_input(text, max_length=5000):
    """
    Sanitize user input
    
    Args:
        text: Input text to sanitize
        max_length: Maximum allowed length
    
    Returns:
        str: Sanitized text
    """
    if not text:
        return ""
    
    # Strip whitespace
    text = text.strip()
    
    # Enforce max length
    if len(text) > max_length:
        text = text[:max_length]
    
    return text


# ============================================
# PAGE ROUTES (GET)
# ============================================

@app.route('/')
@login_required
def index():
    """Dashboard landing page"""
    return render_template('index.html')



@app.route('/campaign-page')
@login_required
def campaign_page():
    """Marketing campaign generator page"""
    return render_template('campaign.html')



@app.route('/pitch-page')
@login_required
def pitch_page():
    """Sales pitch generator page"""
    return render_template('pitch.html')



@app.route('/lead-scoring-page')
@login_required
def lead_scoring_page():
    """Lead qualification and scoring page"""
    return render_template('lead_scoring.html')



# ============================================
# API ENDPOINTS (POST)
# ============================================

@app.route('/campaign', methods=['POST'])
@login_required
def generate_campaign():
    """
    Generate AI-powered marketing campaign
    
    Expected JSON:
        {
            "product": "Product/service description",
            "audience": "Target audience demographics",
            "platforms": "Marketing platforms"
        }
    
    Returns:
        JSON with campaign content or error message
    """
    try:
        data = request.get_json()
        
        # Validate input
        is_valid, error_msg = validate_input(data, ['product', 'audience', 'platforms'])
        if not is_valid:
            return jsonify({
                'error': True,
                'message': error_msg
            }), 400
        
        # Sanitize inputs
        product = sanitize_input(data['product'])
        audience = sanitize_input(data['audience'])
        platforms = sanitize_input(data['platforms'])
        
        # AI System Prompt
        system_prompt = """You are a senior marketing strategist with 15+ years of experience in digital marketing, campaign planning, and brand strategy. You create data-driven, conversion-focused marketing campaigns for B2B and B2C companies. Your campaigns are actionable, measurable, and platform-specific."""
        
        # AI User Prompt
        user_prompt = f"""Create a comprehensive marketing campaign for:

PRODUCT/SERVICE:
{product}

TARGET AUDIENCE:
{audience}

MARKETING PLATFORMS:
{platforms}

Provide a detailed campaign strategy with this exact structure:

1. CAMPAIGN OBJECTIVES
List 2-3 specific, measurable goals (e.g., "Increase qualified leads by 40%", "Boost brand awareness among CTOs")

2. CONTENT IDEAS (Exactly 5)
Provide 5 targeted content ideas optimized for the specified platforms. Include content type, topic, and hook.

3. AD COPY VARIATIONS (Exactly 3)
Create 3 different ad copy options. Each should include:
- Headline (attention-grabbing, under 10 words)
- Body text (compelling, benefit-focused, 2-3 sentences)
- Tone variation (e.g., formal, casual, urgent)

4. CALL-TO-ACTION SUGGESTIONS
List platform-specific CTAs (e.g., "LinkedIn: Download Whitepaper", "Instagram: Swipe Up to Learn More")

5. TRACKING & MEASUREMENT
Define 4-5 key metrics to track (e.g., CTR, conversion rate, cost per lead, engagement rate)

Format with clear headers. Be specific and actionable."""

        # Generate AI response
        result = generate_ai_response(system_prompt, user_prompt, max_tokens=2500)
        
        if not result['success']:
            return jsonify({
                'error': True,
                'message': result['error']
            }), 500
        
        # Return success response
        return jsonify({
            'error': False,
            'campaign': result['content']
        }), 200
    
    except Exception as e:
        app.logger.error(f"Campaign generation error: {e}")
        return jsonify({
            'error': True,
            'message': 'An unexpected error occurred. Please try again.'
        }), 500


@app.route('/pitch', methods=['POST'])
@login_required
def generate_pitch():
    """
    Generate AI-powered sales pitch
    
    Expected JSON:
        {
            "product": "Product/solution name",
            "persona": "Customer persona details"
        }
    
    Returns:
        JSON with pitch content or error message
    """
    try:
        data = request.get_json()
        
        # Validate input
        is_valid, error_msg = validate_input(data, ['product', 'persona'])
        if not is_valid:
            return jsonify({
                'error': True,
                'message': error_msg
            }), 400
        
        # Sanitize inputs
        product = sanitize_input(data['product'])
        persona = sanitize_input(data['persona'])
        
        # AI System Prompt
        system_prompt = """You are a top-performing enterprise sales executive with a track record of closing 7-figure deals. You excel at crafting persuasive, benefit-driven sales pitches that resonate with C-level executives and decision-makers. Your pitches are concise, compelling, and conversion-focused."""
        
        # AI User Prompt
        user_prompt = f"""Create a professional sales pitch for:

PRODUCT/SOLUTION:
{product}

CUSTOMER PERSONA:
{persona}

Provide a structured sales pitch with these exact sections:

1. 30-SECOND ELEVATOR PITCH
A concise, compelling opening (2-3 sentences) that immediately captures attention and communicates core value. Focus on outcomes, not features.

2. VALUE PROPOSITION
A clear, specific statement of the unique value this solution provides. Answer: "Why should they care?" Include quantifiable benefits where possible.

3. KEY DIFFERENTIATORS
List 3-4 enterprise-focused advantages that set this solution apart from competitors. Be specific about competitive advantages (e.g., "20% faster implementation than competitors", "Only solution with real-time inventory sync").

4. STRATEGIC CALL-TO-ACTION
Suggest the next step for the prospect (e.g., "Schedule a 30-minute discovery call", "Request a personalized ROI analysis"). Make it low-friction and valuable.

Tone: Professional, confident, executive-ready. Focus on business outcomes and ROI, not technical jargon."""

        # Generate AI response
        result = generate_ai_response(system_prompt, user_prompt, max_tokens=2000)
        
        if not result['success']:
            return jsonify({
                'error': True,
                'message': result['error']
            }), 500
        
        # Return success response
        return jsonify({
            'error': False,
            'pitch': result['content']
        }), 200
    
    except Exception as e:
        app.logger.error(f"Pitch generation error: {e}")
        return jsonify({
            'error': True,
            'message': 'An unexpected error occurred. Please try again.'
        }), 500


@app.route('/lead-scoring', methods=['POST'])
@login_required
def score_lead():
    """
    AI-powered lead qualification and scoring
    
    Expected JSON:
        {
            "name": "Lead name/company",
            "budget": "Budget details",
            "need": "Business need/pain point",
            "urgency": "Urgency level"
        }
    
    Returns:
        JSON with lead score, classification, and detailed analysis
    """
    try:
        data = request.get_json()
        
        # Validate input
        is_valid, error_msg = validate_input(data, ['name', 'budget', 'need', 'urgency'])
        if not is_valid:
            return jsonify({
                'error': True,
                'message': error_msg
            }), 400
        
        # Sanitize inputs
        name = sanitize_input(data['name'])
        budget = sanitize_input(data['budget'])
        need = sanitize_input(data['need'])
        urgency = sanitize_input(data['urgency'])
        
        # AI System Prompt
        system_prompt = """You are a senior sales operations analyst specializing in lead qualification and scoring. You use the BANT framework (Budget, Authority, Need, Timeline) and predictive analytics to assess lead quality. Your assessments are data-driven, precise, and actionable."""
        
        # AI User Prompt
        user_prompt = f"""Analyze and score this sales lead:

LEAD INFORMATION:
- Name/Company: {name}
- Budget: {budget}
- Business Need: {need}
- Urgency: {urgency}

Provide a comprehensive qualification report with this EXACT structure:

LEAD SCORE: [number from 0-100]

CLASSIFICATION: [Hot / Warm / Lukewarm / Cold]

SCORING BREAKDOWN:
Evaluate each dimension (0-25 points each):
- Budget Alignment: [X/25] - [Explain budget adequacy and approval status]
- Need Severity: [X/25] - [Explain pain point urgency and business impact]
- Urgency Level: [X/25] - [Explain timeline and decision pressure]
- Decision Authority: [X/25] - [Infer authority level from available information]

CONVERSION PROBABILITY: [X%]

DETAILED EXPLANATION:
[2-3 sentences explaining the overall score, why this lead fits the classification, and key risk/opportunity factors]

RECOMMENDED NEXT ACTIONS:
1. [Specific, actionable step - e.g., "Schedule discovery call within 48 hours"]
2. [Specific, actionable step - e.g., "Send ROI calculator and case study"]
3. [Specific, actionable step - e.g., "Identify additional stakeholders"]

SCORING GUIDELINES:
- Hot: 80-100 (High budget, critical need, urgent timeline)
- Warm: 60-79 (Adequate budget, clear need, moderate timeline)
- Lukewarm: 40-59 (Limited budget or unclear need or distant timeline)
- Cold: 0-39 (No budget, weak need, or no timeline)

Be precise. Use actual numbers. Provide actionable insights."""

        # Generate AI response
        result = generate_ai_response(system_prompt, user_prompt, max_tokens=2000)
        
        if not result['success']:
            return jsonify({
                'error': True,
                'message': result['error']
            }), 500
        
        # Parse AI response to extract structured data
        content = result['content']
        
        # Extract lead score
        score = 50  # Default fallback
        score_match = re.search(r'LEAD SCORE:\s*(\d+)', content, re.IGNORECASE)
        if score_match:
            score = int(score_match.group(1))
            # Clamp score to valid range
            score = max(0, min(100, score))
        
        # Extract classification
        classification = 'Lukewarm'  # Default
        class_match = re.search(r'CLASSIFICATION:\s*(Hot|Warm|Lukewarm|Cold)', content, re.IGNORECASE)
        if class_match:
            classification = class_match.group(1).capitalize()
        
        # Return success response with structured data
        return jsonify({
            'error': False,
            'score': score,
            'classification': classification,
            'analysis': content
        }), 200
    
    except Exception as e:
        app.logger.error(f"Lead scoring error: {e}")
        return jsonify({
            'error': True,
            'message': 'An unexpected error occurred. Please try again.'
        }), 500


# ============================================
# ERROR HANDLERS
# ============================================

@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return jsonify({
        'error': True,
        'message': 'Resource not found'
    }), 404


@app.errorhandler(405)
def method_not_allowed(e):
    """Handle 405 errors"""
    return jsonify({
        'error': True,
        'message': 'Method not allowed'
    }), 405


@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors"""
    app.logger.error(f"Internal server error: {e}")
    return jsonify({
        'error': True,
        'message': 'Internal server error'
    }), 500


# ============================================
# APPLICATION STARTUP
# ============================================

if __name__ == '__main__':
    print("\n" + "=" * 70)
    print("🚀 MarketAI Suite - Production Backend Server")
    print("=" * 70)
    print("\n📦 Configuration:")
    print(f"   Model: {GROQ_MODEL}")
    print(f"   Debug Mode: {app.debug}")
    
    # Check API key configuration
    if not GROQ_API_KEY or GROQ_API_KEY == 'your_api_key_here':
        print("\n⚠️  WARNING: Groq API key not configured!")
        print("   Please add your GROQ_API_KEY to the .env file")
        print("   Get your key at: https://console.groq.com/keys\n")
    else:
        print("   API Key: ✅ Configured")
        
        # Test API connection
        test_client = get_groq_client()
        if test_client:
            print("   Connection: ✅ Ready\n")
        else:
            print("   Connection: ⚠️  Could not initialize client\n")
    
    print("📍 Server URL: http://localhost:5000")
    print("=" * 70 + "\n")
    
    # Run Flask app
    app.run(
        debug=True,
        host='0.0.0.0',
        port=5000,
        use_reloader=True
    )
