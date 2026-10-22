from flask import Blueprint, render_template, request, redirect, send_from_directory, current_app
from flask_jwt_extended import decode_token
import os

frontend_bp = Blueprint('frontend', __name__)


@frontend_bp.route('/sw.js')
def service_worker():
    """Service worker at site root for full-scope offline sync."""
    static_dir = os.path.join(current_app.root_path, 'static')
    return send_from_directory(
        static_dir,
        'sw.js',
        mimetype='application/javascript',
    )


@frontend_bp.route('/manifest.webmanifest')
def web_manifest():
    static_dir = os.path.join(current_app.root_path, 'static')
    return send_from_directory(
        static_dir,
        'manifest.webmanifest',
        mimetype='application/manifest+json',
    )


# ========================
# AUTH PAGES
# ========================

@frontend_bp.route('/')
def landing_page():
    token = request.cookies.get('access_token')

    if token:
        try:
            decoded_token = decode_token(token)
            user_role = decoded_token.get('role', 'client')

            if user_role == 'expert':
                return redirect('/expert/dashboard')
            elif user_role == 'admin':
                return redirect('/admin/dashboard')
            else:
                return redirect('/dashboard')  # ❗ FIXED (не /)
        except Exception:
            pass

    return render_template('landing.html')


@frontend_bp.route('/login')
def login_page():
    return render_template('index.html')


@frontend_bp.route('/register')
def register_page():
    ref = request.args.get('ref')

    if ref:
        try:
            from app.referral_systems.service import ReferralService
            service = ReferralService()

            profile = service.register_click(
                referral_code=ref,
                ip=request.remote_addr,
                user_agent=request.headers.get("User-Agent")
            )

            if profile:
                print(f"Click registered from register_page for ref {ref}")
            else:
                print(f"Failed to register click for ref {ref}")

        except Exception as e:
            print(f"Error registering click in register_page: {e}")

    try:
        return render_template('index.html', ref=ref)
    except Exception as e:
        print(f"Error rendering template: {e}")
        return f"Error: {e}", 500

# ========================
# USER DASHBOARD
# ========================

@frontend_bp.route('/dashboard')
def dashboard():
    return render_template('user/dashboard.html')


@frontend_bp.route('/profile')
def profile():
    return render_template('profile.html')


@frontend_bp.route('/create-request')
def create_request():
    return render_template('user/create_request.html')


@frontend_bp.route('/requests/<int:request_id>')
def request_detail(request_id):
    return render_template('user/request_detail.html')


@frontend_bp.route('/my-requests')
def my_requests():
    return render_template('user/my_requests.html')


# ========================
# ADMIN / EXPERT
# ========================

ADMIN_SECTIONS = {
    'dashboard',
    'users',
    'experts',
    'applications',
    'moderations',
    'requests',
    'diagnoses',
    'finance',
    'complaints',
    'diseases',
    'satellite',
    'partners',
    'referrals',
    'ml',
    'ratings',
    'chats',
    'notifications',
    'system',
}


@frontend_bp.route('/admin/dashboard')
def admin_dashboard():
    return render_template('admin/dashboard.html')


@frontend_bp.route('/admin/<section>')
def admin_section(section):
    if section not in ADMIN_SECTIONS:
        return redirect('/admin/dashboard')
    return render_template('admin/dashboard.html')


@frontend_bp.route('/expert/dashboard')
def expert_dashboard():
    return render_template('expert/dashboard.html')


@frontend_bp.route('/expert/requests')
def expert_requests():
    return render_template('expert/requests.html')


@frontend_bp.route('/expert/requests/<int:request_id>')
def expert_request_detail(request_id):
    return render_template('expert/expert_request_detail.html')


@frontend_bp.route('/expert/requests/<int:request_id>/diagnosis')
def expert_create_diagnosis(request_id):
    return render_template('expert/expert_create_diagnosis.html')


@frontend_bp.route('/expert/stats')
def expert_stats():
    return render_template('expert/expert_stats.html')


@frontend_bp.route('/expert/finance')
def expert_finance():
    return render_template('expert/finance.html')


@frontend_bp.route('/expert/<int:expert_id>')
def expert_profiles(expert_id):
    return render_template('expert/public_profile.html')

# ========================
# PAYMENTS
# ========================

@frontend_bp.route('/payments')
def payments():
    return render_template('user/payments.html')


@frontend_bp.route('/mock-payment')
def mock_payment():
    return render_template('mock_payment.html')


# ========================
# CHAT
# ========================

@frontend_bp.route('/chat/<int:request_id>')
def chat_page(request_id):
    return render_template('chat.html')



@frontend_bp.route('/experts')
def experts_list():
    """Страница со списком всех экспертов"""
    return render_template('experts_list.html')

# ========================
# QR
# ========================

@frontend_bp.route('/qr/<string:token>')
def qr_diagnosis(token):
    """Страница диагноза по QR-коду"""
    return render_template('qr/diagnosis.html', token=token)



@frontend_bp.route('/plant-shop')
def plant_shop():
    return render_template('plant_shop.html')