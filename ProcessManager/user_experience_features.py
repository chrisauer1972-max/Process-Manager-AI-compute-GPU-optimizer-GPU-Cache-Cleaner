import tkinter as tk
from tkinter import ttk
import json
import time
import threading
from datetime import datetime

class UserExperienceEnhancer:
    def __init__(self, main_app):
        self.main_app = main_app
        self.user_preferences = self.load_user_preferences()
        self.notification_system = NotificationSystem()
        self.theme_manager = ThemeManager()
        
    def load_user_preferences(self):
        try:
            with open('user_preferences.json', 'r') as f:
                return json.load(f)
        except:
            return {
                'auto_optimize': True,
                'notifications': True,
                'theme': 'dark',
                'startup_mode': 'balanced',
                'optimization_frequency': 300  # 5 minutes
            }
    
    def create_quick_action_bar(self, parent):
        """Create floating quick action bar"""
        quick_bar = tk.Frame(parent, bg='#2d2d2d', relief='raised', bd=2)
        quick_bar.pack(side='top', fill='x', padx=5, pady=5)
        
        # Quick action buttons
        actions = [
            ("⚡", "Quick Boost", self.quick_performance_boost),
            ("🔇", "Silent Mode", self.enable_silent_mode),
            ("🎯", "Focus Mode", self.enable_focus_mode),
            ("💤", "Sleep Mode", self.enable_sleep_mode),
            ("🔄", "Auto Mode", self.enable_auto_mode)
        ]
        
        for icon, tooltip, command in actions:
            btn = tk.Button(quick_bar, text=icon, font=('Segoe UI', 16), 
                           bg='#4CAF50', fg='white', relief='flat',
                           width=3, height=1, command=command)
            btn.pack(side='left', padx=2)
            self.create_tooltip(btn, tooltip)
    
    def create_tooltip(self, widget, text):
        """Create hover tooltip for widgets"""
        def on_enter(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            label = tk.Label(tooltip, text=text, bg='#333', fg='white', 
                           font=('Segoe UI', 9), relief='solid', bd=1)
            label.pack()
            widget.tooltip = tooltip
        
        def on_leave(event):
            if hasattr(widget, 'tooltip'):
                widget.tooltip.destroy()
                del widget.tooltip
        
        widget.bind('<Enter>', on_enter)
        widget.bind('<Leave>', on_leave)
    
    def quick_performance_boost(self):
        """One-click performance boost"""
        threading.Thread(target=self._quick_boost_worker, daemon=True).start()
    
    def _quick_boost_worker(self):
        """Background worker for quick boost"""
        self.notification_system.show_notification("🚀 Quick Boost", "Optimizing system...")
        
        # Clear memory
        import gc
        gc.collect()
        
        # Optimize running processes
        optimized = self.main_app.scan_optimize()
        
        # Network boost
        self.main_app.enhanced.network_priority_boost()
        
        self.notification_system.show_notification("✅ Boost Complete", 
                                                  f"Optimized {optimized} processes")
    
    def enable_silent_mode(self):
        """Enable silent mode - minimal notifications and background optimization"""
        self.user_preferences['notifications'] = False
        self.notification_system.silent_mode = True
        
        # Start background optimization
        threading.Thread(target=self._silent_mode_worker, daemon=True).start()
    
    def _silent_mode_worker(self):
        """Background worker for silent mode"""
        while self.notification_system.silent_mode:
            self.main_app.scan_optimize()
            time.sleep(self.user_preferences['optimization_frequency'])
    
    def enable_focus_mode(self):
        """Focus mode - hibernate distracting apps"""
        distracting_apps = ['discord.exe', 'spotify.exe', 'chrome.exe', 'msedge.exe']
        hibernated = 0
        
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                if proc.info['name'].lower() in [app.lower() for app in distracting_apps]:
                    if self.main_app.hibernate_process(proc.info['pid'], proc.info['name']):
                        hibernated += 1
            except:
                continue
        
        self.notification_system.show_notification("🎯 Focus Mode", 
                                                  f"Hibernated {hibernated} distracting apps")
    
    def enable_sleep_mode(self):
        """Sleep mode - maximum power saving"""
        self.main_app.battery_optimizer.maximum_battery_life()
        self.main_app.enhanced.visual_effects_optimizer('performance')
        
        self.notification_system.show_notification("💤 Sleep Mode", "Power saving enabled")
    
    def enable_auto_mode(self):
        """Auto mode - intelligent optimization based on usage"""
        profile = self.main_app.enhanced.smart_profile_switching()
        
        if profile == 'gaming':
            self.main_app.gaming_mode()
        elif profile == 'productivity':
            self.main_app.productivity_mode()
        else:
            self.main_app.restore_normal()
        
        self.notification_system.show_notification("🔄 Auto Mode", f"Switched to {profile} profile")

class NotificationSystem:
    def __init__(self):
        self.silent_mode = False
        self.notification_history = []
    
    def show_notification(self, title, message, duration=3000):
        """Show system tray notification"""
        if self.silent_mode:
            return
        
        try:
            import win10toast
            toaster = win10toast.ToastNotifier()
            toaster.show_toast(title, message, duration=duration//1000, threaded=True)
        except:
            # Fallback to tkinter notification
            self.show_tkinter_notification(title, message, duration)
        
        # Store in history
        self.notification_history.append({
            'title': title,
            'message': message,
            'timestamp': datetime.now()
        })
    
    def show_tkinter_notification(self, title, message, duration):
        """Fallback notification using tkinter"""
        notification = tk.Toplevel()
        notification.title(title)
        notification.geometry("300x100+{}+{}".format(
            notification.winfo_screenwidth()-320, 50))
        notification.configure(bg='#2d2d2d')
        notification.overrideredirect(True)
        
        # Title
        title_label = tk.Label(notification, text=title, font=('Segoe UI', 12, 'bold'),
                              fg='#00d4aa', bg='#2d2d2d')
        title_label.pack(pady=5)
        
        # Message
        msg_label = tk.Label(notification, text=message, font=('Segoe UI', 10),
                            fg='white', bg='#2d2d2d', wraplength=280)
        msg_label.pack(pady=5)
        
        # Auto close
        notification.after(duration, notification.destroy)

class ThemeManager:
    def __init__(self):
        self.themes = {
            'dark': {
                'bg': '#1e1e1e',
                'fg': 'white',
                'accent': '#00d4aa',
                'button': '#4CAF50'
            },
            'light': {
                'bg': '#f0f0f0',
                'fg': 'black',
                'accent': '#2196F3',
                'button': '#4CAF50'
            },
            'gaming': {
                'bg': '#0d1117',
                'fg': '#58a6ff',
                'accent': '#f85149',
                'button': '#238636'
            },
            'productivity': {
                'bg': '#fafafa',
                'fg': '#24292f',
                'accent': '#0969da',
                'button': '#1f883d'
            }
        }
    
    def apply_theme(self, root, theme_name):
        """Apply theme to the application"""
        if theme_name not in self.themes:
            return
        
        theme = self.themes[theme_name]
        
        # Apply to root
        root.configure(bg=theme['bg'])
        
        # Apply to all child widgets recursively
        self._apply_theme_recursive(root, theme)
    
    def _apply_theme_recursive(self, widget, theme):
        """Recursively apply theme to all widgets"""
        try:
            if isinstance(widget, (tk.Label, tk.Button, tk.Frame)):
                widget.configure(bg=theme['bg'], fg=theme['fg'])
        except:
            pass
        
        for child in widget.winfo_children():
            self._apply_theme_recursive(child, theme)

class PerformanceProfiler:
    def __init__(self):
        self.performance_history = []
        self.benchmarks = {}
    
    def run_quick_benchmark(self):
        """Run quick system benchmark"""
        import time
        import math
        
        # CPU benchmark
        start_time = time.time()
        for i in range(100000):
            math.sqrt(i)
        cpu_score = 1 / (time.time() - start_time) * 1000
        
        # Memory benchmark
        start_time = time.time()
        test_list = [i for i in range(10000)]
        memory_score = 1 / (time.time() - start_time) * 1000
        
        benchmark_result = {
            'timestamp': datetime.now(),
            'cpu_score': cpu_score,
            'memory_score': memory_score,
            'overall_score': (cpu_score + memory_score) / 2
        }
        
        self.benchmarks[datetime.now()] = benchmark_result
        return benchmark_result
    
    def compare_performance(self):
        """Compare current performance with historical data"""
        if len(self.benchmarks) < 2:
            return None
        
        recent = list(self.benchmarks.values())[-1]
        baseline = list(self.benchmarks.values())[0]
        
        improvement = {
            'cpu_improvement': ((recent['cpu_score'] - baseline['cpu_score']) / baseline['cpu_score']) * 100,
            'memory_improvement': ((recent['memory_score'] - baseline['memory_score']) / baseline['memory_score']) * 100,
            'overall_improvement': ((recent['overall_score'] - baseline['overall_score']) / baseline['overall_score']) * 100
        }
        
        return improvement

class SmartRecommendations:
    def __init__(self, main_app):
        self.main_app = main_app
        self.user_behavior = {}
    
    def analyze_usage_patterns(self):
        """Analyze user behavior and make recommendations"""
        current_processes = [p.name() for p in psutil.process_iter()]
        current_hour = datetime.now().hour
        
        # Track usage patterns
        if current_hour not in self.user_behavior:
            self.user_behavior[current_hour] = {}
        
        for process in current_processes:
            if process not in self.user_behavior[current_hour]:
                self.user_behavior[current_hour][process] = 0
            self.user_behavior[current_hour][process] += 1
    
    def get_recommendations(self):
        """Get personalized recommendations"""
        recommendations = []
        
        # Analyze current system state
        cpu_usage = psutil.cpu_percent()
        memory_usage = psutil.virtual_memory().percent
        
        if cpu_usage > 80:
            recommendations.append({
                'type': 'performance',
                'title': 'High CPU Usage Detected',
                'description': 'Consider enabling Gaming Mode or closing unnecessary applications',
                'action': 'gaming_mode'
            })
        
        if memory_usage > 85:
            recommendations.append({
                'type': 'memory',
                'title': 'High Memory Usage',
                'description': 'Enable memory compression or hibernate unused applications',
                'action': 'memory_optimize'
            })
        
        # Time-based recommendations
        current_hour = datetime.now().hour
        if 9 <= current_hour <= 17:  # Work hours
            recommendations.append({
                'type': 'productivity',
                'title': 'Work Hours Detected',
                'description': 'Switch to Productivity Mode for better focus',
                'action': 'productivity_mode'
            })
        elif 18 <= current_hour <= 23:  # Evening
            recommendations.append({
                'type': 'entertainment',
                'title': 'Evening Hours',
                'description': 'Consider Gaming Mode if playing games',
                'action': 'gaming_mode'
            })
        
        return recommendations

# Integration function
def integrate_user_experience(main_app):
    """Integrate all user experience enhancements"""
    ux_enhancer = UserExperienceEnhancer(main_app)
    profiler = PerformanceProfiler()
    recommendations = SmartRecommendations(main_app)
    
    # Add to main app
    main_app.ux_enhancer = ux_enhancer
    main_app.profiler = profiler
    main_app.recommendations = recommendations
    
    # Create UI elements
    ux_enhancer.create_quick_action_bar(main_app.root)
    
    # Start background services
    threading.Thread(target=recommendations.analyze_usage_patterns, daemon=True).start()
    
    return ux_enhancer