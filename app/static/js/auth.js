/* ========================================
   SewaSathi – Auth Page Logic
   ======================================== */

// --- Login ---
function initLoginPage() {
    const form = document.getElementById('loginForm');
    if (!form) return;

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const btn = form.querySelector('.auth-btn');
        const originalText = btn.innerHTML;
        btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Logging in...';
        btn.disabled = true;

        const email = form.querySelector('[name="email"]').value;
        const password = form.querySelector('[name="password"]').value;

        const result = await api('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ email, password })
        });

        if (result.success) {
            localStorage.setItem('token', result.data.token);
            localStorage.setItem('user', JSON.stringify(result.data.user));
            showToast('Login successful! Redirecting...', 'success');
            setTimeout(() => {
                if (result.data.user.role === 'worker') {
                    window.location.href = '/worker-dashboard';
                } else {
                    window.location.href = '/dashboard';
                }
            }, 1000);
        } else {
            showToast(result.message || 'Invalid email or password', 'error');
            btn.innerHTML = originalText;
            btn.disabled = false;
        }
    });
}

// --- Register ---
function initRegisterPage() {
    const form = document.getElementById('registerForm');
    if (!form) return;

    // Role change handler
    const roleSelect = document.getElementById('role');
    const workerFields = document.getElementById('workerFields');
    if (roleSelect && workerFields) {
        roleSelect.addEventListener('change', () => {
            workerFields.style.display = roleSelect.value === 'worker' ? 'block' : 'none';
        });
    }

    // Password strength
    const passwordInput = document.getElementById('password');
    const strengthBar = document.getElementById('passwordStrength');
    if (passwordInput && strengthBar) {
        passwordInput.addEventListener('input', () => {
            const pw = passwordInput.value;
            if (!pw) { strengthBar.className = 'password-strength-bar'; return; }
            let score = 0;
            if (pw.length >= 8) score++;
            if (/[a-z]/.test(pw)) score++;
            if (/[A-Z]/.test(pw)) score++;
            if (/[0-9]/.test(pw)) score++;
            if (/[^a-zA-Z0-9]/.test(pw)) score++;
            if (score <= 2) strengthBar.className = 'password-strength-bar strength-weak';
            else if (score <= 4) strengthBar.className = 'password-strength-bar strength-medium';
            else strengthBar.className = 'password-strength-bar strength-strong';
        });
    }

    // Define global modal close function
    window.closeOtpModal = function() {
        document.getElementById('otpModal').classList.remove('active');
    };

    let otpCountdownTimer = null;

    function startOtpTimer(seconds = 60) {
        const timerDisplay = document.getElementById('otpTimerDisplay');
        const resendBtn = document.getElementById('modalResendBtn');
        timerDisplay.style.display = 'inline';
        resendBtn.style.display = 'none';
        
        if (otpCountdownTimer) clearInterval(otpCountdownTimer);
        
        timerDisplay.innerText = `Resend code in ${seconds}s`;
        otpCountdownTimer = setInterval(() => {
            seconds--;
            timerDisplay.innerText = `Resend code in ${seconds}s`;
            if (seconds <= 0) {
                clearInterval(otpCountdownTimer);
                timerDisplay.style.display = 'none';
                resendBtn.style.display = 'inline';
            }
        }, 1000);
    }

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const password = form.querySelector('[name="password"]').value;
        const confirmPassword = form.querySelector('[name="confirmPassword"]').value;
        const email = form.querySelector('[name="email"]').value;

        if (password !== confirmPassword) {
            showToast('Passwords do not match!', 'error');
            return;
        }
        if (password.length < 6) {
            showToast('Password must be at least 6 characters', 'error');
            return;
        }

        const btn = form.querySelector('.auth-btn');
        const originalText = btn.innerHTML;
        btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Sending OTP...';
        btn.disabled = true;

        const result = await api('/auth/send-otp', {
            method: 'POST',
            body: JSON.stringify({ email })
        });

        btn.innerHTML = originalText;
        btn.disabled = false;

        if (result.success) {
            showToast('OTP sent to your email!', 'success');
            document.getElementById('modalEmailDisplay').innerText = email;
            document.getElementById('otpModal').classList.add('active');
            document.getElementById('modalOtpInput').value = '';
            document.getElementById('modalOtpInput').focus();
            startOtpTimer();
        } else {
            showToast(result.message || 'Failed to send OTP', 'error');
        }
    });

    const modalResendBtn = document.getElementById('modalResendBtn');
    if (modalResendBtn) {
        modalResendBtn.addEventListener('click', async () => {
            const email = form.querySelector('[name="email"]').value;
            modalResendBtn.innerText = 'Sending...';
            const result = await api('/auth/send-otp', {
                method: 'POST',
                body: JSON.stringify({ email })
            });
            modalResendBtn.innerText = 'Resend OTP';
            if (result.success) {
                showToast('OTP resent successfully!', 'success');
                startOtpTimer();
            } else {
                showToast(result.message || 'Failed to resend OTP', 'error');
            }
        });
    }

    const verifyRegisterBtn = document.getElementById('verifyRegisterBtn');
    if (verifyRegisterBtn) {
        verifyRegisterBtn.addEventListener('click', async () => {
            const otpValue = document.getElementById('modalOtpInput').value.trim();
            if (!otpValue || otpValue.length !== 6) {
                showToast('Please enter the 6-digit OTP code', 'error');
                return;
            }

            const originalText = verifyRegisterBtn.innerHTML;
            verifyRegisterBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Verifying...';
            verifyRegisterBtn.disabled = true;

            let cityValue = form.querySelector('[name="city"]').value;
            if (cityValue === 'Other') {
                const otherInput = document.getElementById('otherCityInput');
                if (otherInput && otherInput.value.trim() !== '') {
                    cityValue = otherInput.value.trim();
                } else {
                    showToast('Please enter your city name', 'error');
                    verifyRegisterBtn.innerHTML = originalText;
                    verifyRegisterBtn.disabled = false;
                    return;
                }
            }

            const data = {
                name: form.querySelector('[name="name"]').value,
                email: form.querySelector('[name="email"]').value,
                password: form.querySelector('[name="password"]').value,
                phone: form.querySelector('[name="phone"]').value,
                city: cityValue,
                otp: otpValue,
                role: form.querySelector('[name="role"]').value || 'customer',
            };

            // Worker-specific fields
            if (data.role === 'worker') {
                const categoryEl = form.querySelector('[name="category"]');
                const rateEl = form.querySelector('[name="hourly_rate"]');
                const expEl = form.querySelector('[name="experience"]');
                if (categoryEl) data.category = categoryEl.value;
                if (rateEl) data.hourly_rate = parseFloat(rateEl.value) || 500;
                if (expEl) data.experience = parseInt(expEl.value) || 1;
            }

            const result = await api('/auth/register', {
                method: 'POST',
                body: JSON.stringify(data)
            });

            if (result.success) {
                localStorage.setItem('token', result.data.token);
                localStorage.setItem('user', JSON.stringify(result.data.user));
                showToast('Account created successfully!', 'success');
                window.closeOtpModal();
                setTimeout(() => {
                    if (result.data.user.role === 'worker') {
                        window.location.href = '/worker-dashboard';
                    } else {
                        window.location.href = '/dashboard';
                    }
                }, 1000);
            } else {
                showToast(result.message || 'Registration failed', 'error');
                verifyRegisterBtn.innerHTML = originalText;
                verifyRegisterBtn.disabled = false;
            }
        });
    }
}

function initPasswordToggles() {
    document.querySelectorAll('.toggle-password').forEach(btn => {
        btn.addEventListener('click', function() {
            const input = this.parentElement.querySelector('input');
            const icon = this.querySelector('i');
            if (input && input.type === 'password') {
                input.type = 'text';
                icon.classList.remove('fa-eye');
                icon.classList.add('fa-eye-slash');
            } else if (input) {
                input.type = 'password';
                icon.classList.remove('fa-eye-slash');
                icon.classList.add('fa-eye');
            }
        });
    });
}

document.addEventListener('DOMContentLoaded', () => {
    initLoginPage();
    initRegisterPage();
    initPasswordToggles();
});
