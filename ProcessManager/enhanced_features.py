import psutil
import subprocess
import json
import time
import threading
from datetime import datetime, timedelta

class EnhancedFeatures:
    def __init__(self):
        self.auto_profiles = {}
        self.network_monitor = NetworkOptimizer()
        self.scheduler = SmartScheduler()
        self.battery_optimizer = BatteryOptimizer()
        
    def smart_profile_switching(self):
        """Auto-switch profiles based on running applications"""
        gaming_apps = ['steam.exe', 'epicgameslauncher.exe', 'battle.net.exe']
        work_apps = ['winword.exe', 'excel.exe', 'code.exe', 'devenv.exe']
        
        current_processes = [p.name().lower() for p in psutil.process_iter()]
        
        if any(app in current_processes for app in gaming_apps):
            return 'gaming'
        elif any(app in current_processes for app in work_apps):
            return 'productivity'
        return 'balanced'
    
    def network_priority_boost(self):
        """Optimize network settings for active applications"""
        try:
            # Increase network buffer sizes
            subprocess.run(['netsh', 'int', 'tcp', 'set', 'global', 'autotuninglevel=normal'], capture_output=True)
            # Optimize TCP chimney
            subprocess.run(['netsh', 'int', 'tcp', 'set', 'global', 'chimney=enabled'], capture_output=True)
            # Set network throttling
            subprocess.run(['reg', 'add', 'HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile', 
                          '/v', 'NetworkThrottlingIndex', '/t', 'REG_DWORD', '/d', '10', '/f'], capture_output=True)
            return True
        except:
            return False
    
    def disk_performance_boost(self):
        """Safe disk optimization without defragmentation"""
        try:
            # Enable write caching
            subprocess.run(['powershell', '-Command', 
                          'Get-PhysicalDisk | Set-PhysicalDisk -WriteCachePolicy WriteBack'], capture_output=True)
            # Optimize prefetch
            subprocess.run(['reg', 'add', 'HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management\\PrefetchParameters',
                          '/v', 'EnablePrefetcher', '/t', 'REG_DWORD', '/d', '3', '/f'], capture_output=True)
            return True
        except:
            return False
    
    def memory_compression_toggle(self, enable=True):
        """Toggle Windows memory compression"""
        try:
            state = 'Enable' if enable else 'Disable'
            subprocess.run(['powershell', '-Command', f'{state}-MMAgent -MemoryCompression'], capture_output=True)
            return True
        except:
            return False
    
    def visual_effects_optimizer(self, mode='performance'):
        """Optimize visual effects for performance or quality"""
        try:
            if mode == 'performance':
                value = '2'  # Adjust for best performance
            elif mode == 'quality':
                value = '0'  # Let Windows choose
            else:
                value = '1'  # Custom
                
            subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\VisualEffects',
                          '/v', 'VisualFXSetting', '/t', 'REG_DWORD', '/d', value, '/f'], capture_output=True)
            return True
        except:
            return False

class NetworkOptimizer:
    def __init__(self):
        self.original_settings = {}
    
    def optimize_for_gaming(self):
        """Optimize network for low latency gaming"""
        commands = [
            ['netsh', 'int', 'tcp', 'set', 'global', 'autotuninglevel=disabled'],
            ['netsh', 'int', 'tcp', 'set', 'global', 'rss=enabled'],
            ['netsh', 'int', 'tcp', 'set', 'global', 'netdma=enabled']
        ]
        
        for cmd in commands:
            try:
                subprocess.run(cmd, capture_output=True)
            except:
                continue
    
    def optimize_for_streaming(self):
        """Optimize network for content streaming"""
        try:
            # Increase receive window
            subprocess.run(['netsh', 'int', 'tcp', 'set', 'global', 'autotuninglevel=normal'], capture_output=True)
            # Enable large send offload
            subprocess.run(['powershell', '-Command', 
                          'Get-NetAdapterLso | Enable-NetAdapterLso'], capture_output=True)
            return True
        except:
            return False

class SmartScheduler:
    def __init__(self):
        self.scheduled_tasks = []
    
    def schedule_optimization(self, time_str, optimization_type):
        """Schedule optimizations at specific times"""
        try:
            # Create Windows scheduled task
            task_name = f"ProcessManager_{optimization_type}_{int(time.time())}"
            
            subprocess.run(['schtasks', '/create', '/tn', task_name, '/tr', 
                          f'python advanced_process_manager.py --mode {optimization_type}',
                          '/sc', 'daily', '/st', time_str], capture_output=True)
            
            self.scheduled_tasks.append(task_name)
            return True
        except:
            return False
    
    def auto_night_mode(self):
        """Automatically switch to power saving at night"""
        current_hour = datetime.now().hour
        if 22 <= current_hour or current_hour <= 6:  # 10 PM to 6 AM
            return 'power_saver'
        return None

class BatteryOptimizer:
    def __init__(self):
        self.battery_profiles = {
            'maximum_battery': self.maximum_battery_life,
            'balanced_battery': self.balanced_battery,
            'performance_battery': self.performance_on_battery
        }
    
    def get_battery_status(self):
        """Get current battery status"""
        try:
            battery = psutil.sensors_battery()
            if battery:
                return {
                    'percent': battery.percent,
                    'plugged': battery.power_plugged,
                    'time_left': battery.secsleft if battery.secsleft != psutil.POWER_TIME_UNLIMITED else None
                }
        except:
            pass
        return None
    
    def maximum_battery_life(self):
        """Optimize for maximum battery life"""
        commands = [
            'powercfg /setactive a1841308-3541-4fab-bc81-f71556f20b4a',  # Power saver
            'powershell -Command "Set-DisplayBrightness -Brightness 30"',
            'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Power" /v HibernateEnabled /t REG_DWORD /d 1 /f'
        ]
        
        for cmd in commands:
            try:
                subprocess.run(cmd, shell=True, capture_output=True)
            except:
                continue
    
    def balanced_battery(self):
        """Balanced battery optimization"""
        subprocess.run('powercfg /setactive 381b4222-f694-41f0-9685-ff5bb260df2e', 
                      shell=True, capture_output=True)
    
    def performance_on_battery(self):
        """Performance mode with battery considerations"""
        # High performance but with some battery optimizations
        commands = [
            'powercfg /setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c',
            'powercfg /change standby-timeout-dc 15',  # Standby after 15 min on battery
            'powercfg /change hibernate-timeout-dc 30'  # Hibernate after 30 min
        ]
        
        for cmd in commands:
            try:
                subprocess.run(cmd, shell=True, capture_output=True)
            except:
                continue

class GameModeEnhancer:
    def __init__(self):
        self.game_processes = []
    
    def detect_games(self):
        """Detect running games and optimize accordingly"""
        game_indicators = ['.exe', 'game', 'launcher', 'steam', 'epic', 'origin', 'uplay']
        
        for proc in psutil.process_iter(['pid', 'name', 'exe']):
            try:
                if proc.info['exe'] and any(indicator in proc.info['exe'].lower() for indicator in game_indicators):
                    # Check if it's actually a game (high GPU usage, fullscreen, etc.)
                    if self.is_likely_game(proc):
                        self.game_processes.append(proc.info)
            except:
                continue
    
    def is_likely_game(self, process):
        """Heuristic to determine if process is likely a game"""
        try:
            # Check CPU usage (games typically use significant CPU)
            cpu_percent = process.cpu_percent(interval=1)
            if cpu_percent > 10:  # Arbitrary threshold
                return True
        except:
            pass
        return False
    
    def boost_game_performance(self, pid):
        """Boost specific game performance"""
        try:
            # Set high priority
            subprocess.run(['wmic', 'process', 'where', f'ProcessId={pid}', 
                          'CALL', 'SetPriority', '128'], capture_output=True)  # High priority
            
            # Set CPU affinity to performance cores (if available)
            subprocess.run(['powershell', '-Command', 
                          f'$proc = Get-Process -Id {pid}; $proc.ProcessorAffinity = 0xFF'], 
                          capture_output=True)
            return True
        except:
            return False

class SystemHealthMonitor:
    def __init__(self):
        self.health_metrics = {}
        self.alerts = []
    
    def check_system_health(self):
        """Comprehensive system health check"""
        health_report = {
            'cpu_usage': psutil.cpu_percent(interval=1),
            'memory_usage': psutil.virtual_memory().percent,
            'disk_usage': psutil.disk_usage('/').percent,
            'temperature': self.get_temperature(),
            'running_processes': len(psutil.pids()),
            'network_connections': len(psutil.net_connections())
        }
        
        # Generate alerts for concerning metrics
        if health_report['cpu_usage'] > 90:
            self.alerts.append("High CPU usage detected")
        if health_report['memory_usage'] > 85:
            self.alerts.append("High memory usage detected")
        if health_report['temperature'] and health_report['temperature'] > 80:
            self.alerts.append("High temperature detected")
            
        return health_report
    
    def get_temperature(self):
        """Get system temperature safely"""
        try:
            # Try multiple methods to get temperature
            temps = psutil.sensors_temperatures()
            if temps:
                for name, entries in temps.items():
                    for entry in entries:
                        if entry.current:
                            return entry.current
        except:
            pass
        return None
    
    def suggest_optimizations(self, health_report):
        """Suggest optimizations based on system health"""
        suggestions = []
        
        if health_report['cpu_usage'] > 80:
            suggestions.append("Consider closing unnecessary applications")
        if health_report['memory_usage'] > 80:
            suggestions.append("Enable memory compression or close memory-heavy apps")
        if health_report['disk_usage'] > 90:
            suggestions.append("Free up disk space for better performance")
            
        return suggestions

class AutoTuner:
    def __init__(self):
        self.learning_data = {}
        self.user_patterns = {}
    
    def learn_usage_patterns(self):
        """Learn user's application usage patterns"""
        current_time = datetime.now()
        current_processes = [p.name() for p in psutil.process_iter()]
        
        hour_key = current_time.hour
        if hour_key not in self.user_patterns:
            self.user_patterns[hour_key] = {}
        
        for process in current_processes:
            if process not in self.user_patterns[hour_key]:
                self.user_patterns[hour_key][process] = 0
            self.user_patterns[hour_key][process] += 1
    
    def predict_needed_apps(self):
        """Predict which apps user will likely need"""
        current_hour = datetime.now().hour
        if current_hour in self.user_patterns:
            # Return most commonly used apps at this time
            apps = self.user_patterns[current_hour]
            return sorted(apps.items(), key=lambda x: x[1], reverse=True)[:5]
        return []
    
    def auto_optimize_based_on_patterns(self):
        """Automatically optimize based on learned patterns"""
        predicted_apps = self.predict_needed_apps()
        
        # Pre-load frequently used apps
        for app_name, frequency in predicted_apps:
            if frequency > 10:  # Used frequently at this time
                # Could pre-warm the app or ensure it has good priority
                pass

# Integration with main GUI
def add_enhanced_features_to_gui(main_app):
    """Add enhanced features to the main application"""
    
    # Add new buttons to the GUI
    enhanced_frame = tk.LabelFrame(main_app.root, text="Enhanced Features", 
                                  font=('Segoe UI', 14, 'bold'), fg='white', bg='#3d3d3d')
    enhanced_frame.pack(fill='x', pady=10)
    
    # Smart features
    main_app.create_button(enhanced_frame, "🧠 Auto Profile Switch", 
                          lambda: main_app.enhanced.smart_profile_switching(), '#00BCD4')
    main_app.create_button(enhanced_frame, "🌐 Network Boost", 
                          lambda: main_app.enhanced.network_priority_boost(), '#009688')
    main_app.create_button(enhanced_frame, "💾 Disk Optimize", 
                          lambda: main_app.enhanced.disk_performance_boost(), '#795548')
    main_app.create_button(enhanced_frame, "🔋 Battery Mode", 
                          lambda: main_app.battery_optimize(), '#FF9800')
    main_app.create_button(enhanced_frame, "🎮 Game Detector", 
                          lambda: main_app.auto_game_boost(), '#E91E63')
    main_app.create_button(enhanced_frame, "📊 Health Check", 
                          lambda: main_app.system_health_check(), '#3F51B5')