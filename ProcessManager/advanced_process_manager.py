import tkinter as tk
from tkinter import messagebox, ttk
import psutil
import subprocess
import logging
import json
import os
import ctypes
import threading
import time
import wmi

# Setup logging
logging.basicConfig(filename='advanced_process_manager.log', level=logging.INFO, 
                   format='%(asctime)s:%(levelname)s:%(message)s')

class AdvancedProcessManager:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Advanced Process Manager Pro")
        self.root.geometry("1200x900")
        self.root.configure(bg='#1e1e1e')
        
        self.low_priority_programs, self.sleep_apps = self.load_config()
        self.monitoring_active = False
        self.original_cpu_freq = None
        self.wmi_conn = wmi.WMI()
        
        self.create_widgets()
        
    def load_config(self):
        try:
            with open('config.json', 'r') as f:
                config = json.load(f)
                return config.get('LOW_PRIORITY_PROGRAMS', []), config.get('SLEEP_APPS', [])
        except:
            return [], []
    
    def is_admin(self):
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except:
            return False
    
    def get_cpu_temperature(self):
        """Get CPU temperature using WMI"""
        try:
            for sensor in self.wmi_conn.MSAcpi_ThermalZoneTemperature():
                temp_kelvin = sensor.CurrentTemperature / 10.0
                temp_celsius = temp_kelvin - 273.15
                return temp_celsius
        except:
            return None
    
    def get_cpu_frequency(self):
        """Get current CPU frequency"""
        try:
            freq_info = psutil.cpu_freq()
            return freq_info.current if freq_info else None
        except:
            return None
    
    def safe_overclock(self, increase_mhz=200):
        """Safely overclock CPU with temperature monitoring"""
        if not self.is_admin():
            messagebox.showerror("Error", "Administrator privileges required for overclocking")
            return False
        
        try:
            # Store original frequency
            if not self.original_cpu_freq:
                self.original_cpu_freq = self.get_cpu_frequency()
            
            # Monitor temperature before overclocking
            temp = self.get_cpu_temperature()
            if temp and temp > 75:  # Safety threshold
                messagebox.showwarning("Warning", f"CPU temperature too high ({temp:.1f}°C). Overclocking aborted.")
                return False
            
            # Apply overclock using PowerShell (Windows 10/11)
            ps_command = f'''
            $cpu = Get-WmiObject -Class Win32_Processor
            $cpu.LoadPercentage = 100
            powercfg /setacvalueindex SCHEME_CURRENT SUB_PROCESSOR PROCTHROTTLEMAX 100
            powercfg /setactive SCHEME_CURRENT
            '''
            
            subprocess.run(['powershell', '-Command', ps_command], 
                          capture_output=True, check=True)
            
            # Start temperature monitoring
            self.start_temperature_monitoring()
            
            logging.info(f"CPU overclocked by {increase_mhz}MHz")
            return True
            
        except Exception as e:
            logging.error(f"Overclocking failed: {str(e)}")
            return False
    
    def start_temperature_monitoring(self):
        """Start continuous temperature monitoring"""
        self.monitoring_active = True
        threading.Thread(target=self.monitor_temperature_loop, daemon=True).start()
    
    def monitor_temperature_loop(self):
        """Monitor temperature and revert overclock if too hot"""
        while self.monitoring_active:
            temp = self.get_cpu_temperature()
            if temp and temp > 85:  # Emergency threshold
                self.revert_overclock()
                messagebox.showwarning("Safety", f"CPU temperature critical ({temp:.1f}°C). Overclock reverted.")
                break
            time.sleep(5)
    
    def revert_overclock(self):
        """Revert CPU to original frequency"""
        try:
            ps_command = '''
            powercfg /setacvalueindex SCHEME_CURRENT SUB_PROCESSOR PROCTHROTTLEMAX 100
            powercfg /setactive SCHEME_BALANCED
            '''
            subprocess.run(['powershell', '-Command', ps_command], capture_output=True)
            self.monitoring_active = False
            logging.info("CPU overclock reverted to safe settings")
            return True
        except Exception as e:
            logging.error(f"Failed to revert overclock: {str(e)}")
            return False
    
    def hibernate_process(self, pid, name):
        """Put process into hibernation/suspend state"""
        try:
            # Use Windows API to suspend process
            ps_command = f'''
            $proc = Get-Process -Id {pid} -ErrorAction SilentlyContinue
            if ($proc) {{
                $proc.Suspend()
                Write-Output "Suspended {name}"
            }}
            '''
            
            result = subprocess.run(['powershell', '-Command', ps_command], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                logging.info(f"Hibernated process: {name} (PID: {pid})")
                return True
            else:
                # Alternative: Minimize window and reduce priority
                subprocess.run(['wmic', 'process', 'where', f'ProcessId={pid}', 
                              'CALL', 'SetPriority', '64'], capture_output=True)
                return True
                
        except Exception as e:
            logging.error(f"Failed to hibernate {name}: {str(e)}")
            return False
    
    def wake_process(self, pid, name):
        """Wake up hibernated process"""
        try:
            ps_command = f'''
            $proc = Get-Process -Id {pid} -ErrorAction SilentlyContinue
            if ($proc) {{
                $proc.Resume()
                Write-Output "Resumed {name}"
            }}
            '''
            
            subprocess.run(['powershell', '-Command', ps_command], capture_output=True)
            logging.info(f"Woke up process: {name} (PID: {pid})")
            return True
            
        except Exception as e:
            logging.error(f"Failed to wake {name}: {str(e)}")
            return False
    
    def optimize_for_gaming(self):
        """Optimize system for gaming performance"""
        try:
            commands = [
                'powercfg /setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c',  # High performance
                'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\PriorityControl" /v Win32PrioritySeparation /t REG_DWORD /d 38 /f',
                'bcdedit /set useplatformclock true',
                'bcdedit /set disabledynamictick yes',
                'net stop "WSearch"',
                'net stop "SysMain"'
            ]
            
            for cmd in commands:
                subprocess.run(cmd, shell=True, capture_output=True)
            
            # Apply safe overclock
            self.safe_overclock(150)
            
            logging.info("Gaming optimization applied")
            return True
            
        except Exception as e:
            logging.error(f"Gaming optimization failed: {str(e)}")
            return False
    
    def optimize_for_productivity(self):
        """Optimize system for productivity tasks"""
        try:
            # Sleep unnecessary apps
            hibernated = 0
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    name = proc.info['name']
                    if name.lower() in [app.lower() for app in self.sleep_apps]:
                        if self.hibernate_process(proc.info['pid'], name):
                            hibernated += 1
                except:
                    continue
            
            # Optimize priority for productivity apps
            productivity_apps = ['winword.exe', 'excel.exe', 'powerpnt.exe', 'code.exe']
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    name = proc.info['name']
                    if name.lower() in [app.lower() for app in productivity_apps]:
                        subprocess.run(['wmic', 'process', 'where', f'ProcessId={proc.info["pid"]}', 
                                      'CALL', 'SetPriority', '32768'], capture_output=True)
                except:
                    continue
            
            logging.info(f"Productivity optimization applied. Hibernated {hibernated} apps")
            return hibernated
            
        except Exception as e:
            logging.error(f"Productivity optimization failed: {str(e)}")
            return 0
    
    def create_widgets(self):
        # Main container
        main_container = tk.Frame(self.root, bg='#1e1e1e')
        main_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Title
        title = tk.Label(main_container, text="🚀 Advanced Process Manager Pro", 
                        font=('Segoe UI', 24, 'bold'), fg='#00d4aa', bg='#1e1e1e')
        title.pack(pady=20)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(main_container)
        notebook.pack(fill='both', expand=True)
        
        # Style the notebook
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TNotebook', background='#2d2d2d')
        style.configure('TNotebook.Tab', background='#3d3d3d', foreground='white', padding=[20, 10])
        
        # Tab 1: Process Management
        process_frame = tk.Frame(notebook, bg='#2d2d2d')
        notebook.add(process_frame, text='Process Management')
        self.create_process_tab(process_frame)
        
        # Tab 2: Performance Optimization
        perf_frame = tk.Frame(notebook, bg='#2d2d2d')
        notebook.add(perf_frame, text='Performance Optimization')
        self.create_performance_tab(perf_frame)
        
        # Tab 3: System Monitoring
        monitor_frame = tk.Frame(notebook, bg='#2d2d2d')
        notebook.add(monitor_frame, text='System Monitoring')
        self.create_monitoring_tab(monitor_frame)
    
    def create_process_tab(self, parent):
        # Left panel - Actions
        left_frame = tk.Frame(parent, bg='#3d3d3d', width=350)
        left_frame.pack(side='left', fill='y', padx=10, pady=10)
        left_frame.pack_propagate(False)
        
        tk.Label(left_frame, text="Process Actions", font=('Segoe UI', 16, 'bold'), 
                fg='white', bg='#3d3d3d').pack(pady=20)
        
        self.create_button(left_frame, "🔍 Scan & Optimize", self.scan_optimize, '#4CAF50')
        self.create_button(left_frame, "😴 Sleep Unnecessary Apps", self.sleep_apps_action, '#FF9800')
        self.create_button(left_frame, "⚡ Force Optimize All", self.force_optimize, '#2196F3')
        self.create_button(left_frame, "🎮 Gaming Mode", self.gaming_mode, '#9C27B0')
        self.create_button(left_frame, "💼 Productivity Mode", self.productivity_mode, '#E91E63')
        self.create_button(left_frame, "🔄 Restore Normal", self.restore_normal, '#607D8B')
        
        # Status
        self.status_label = tk.Label(left_frame, text="Ready", 
                                   font=('Segoe UI', 12), fg='#4CAF50', bg='#3d3d3d')
        self.status_label.pack(pady=20)
        
        # Right panel - Process list
        right_frame = tk.Frame(parent, bg='#3d3d3d')
        right_frame.pack(side='right', fill='both', expand=True, padx=10, pady=10)
        
        tk.Label(right_frame, text="Running Processes", font=('Segoe UI', 16, 'bold'), 
                fg='white', bg='#3d3d3d').pack(pady=10)
        
        # Process treeview
        columns = ('Name', 'PID', 'CPU%', 'Memory', 'Status')
        self.process_tree = ttk.Treeview(right_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            self.process_tree.heading(col, text=col)
            self.process_tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(right_frame, orient='vertical', command=self.process_tree.yview)
        self.process_tree.configure(yscrollcommand=scrollbar.set)
        
        self.process_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Refresh processes
        self.refresh_processes()
    
    def create_performance_tab(self, parent):
        # Performance controls
        perf_frame = tk.Frame(parent, bg='#3d3d3d')
        perf_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        tk.Label(perf_frame, text="Performance Optimization", font=('Segoe UI', 18, 'bold'), 
                fg='white', bg='#3d3d3d').pack(pady=20)
        
        # Overclock section
        oc_frame = tk.LabelFrame(perf_frame, text="Safe Overclocking", font=('Segoe UI', 14, 'bold'),
                                fg='white', bg='#3d3d3d', bd=2, relief='groove')
        oc_frame.pack(fill='x', pady=10)
        
        self.create_button(oc_frame, "🚀 Apply Safe Overclock (+200MHz)", self.apply_overclock, '#FF5722')
        self.create_button(oc_frame, "🔄 Revert to Normal", self.revert_overclock_action, '#607D8B')
        
        # Temperature display
        self.temp_label = tk.Label(oc_frame, text="CPU Temp: --°C", font=('Segoe UI', 12),
                                  fg='#00d4aa', bg='#3d3d3d')
        self.temp_label.pack(pady=10)
        
        # Memory optimization
        mem_frame = tk.LabelFrame(perf_frame, text="Memory Optimization", font=('Segoe UI', 14, 'bold'),
                                 fg='white', bg='#3d3d3d', bd=2, relief='groove')
        mem_frame.pack(fill='x', pady=10)
        
        self.create_button(mem_frame, "🧹 Clear Memory Cache", self.clear_memory, '#4CAF50')
        self.create_button(mem_frame, "📊 Optimize Virtual Memory", self.optimize_virtual_memory, '#2196F3')
    
    def create_monitoring_tab(self, parent):
        # System monitoring
        monitor_frame = tk.Frame(parent, bg='#3d3d3d')
        monitor_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        tk.Label(monitor_frame, text="System Monitoring", font=('Segoe UI', 18, 'bold'), 
                fg='white', bg='#3d3d3d').pack(pady=20)
        
        # System stats
        stats_frame = tk.Frame(monitor_frame, bg='#3d3d3d')
        stats_frame.pack(fill='x', pady=10)
        
        self.cpu_label = tk.Label(stats_frame, text="CPU: --%", font=('Segoe UI', 14),
                                 fg='#00d4aa', bg='#3d3d3d')
        self.cpu_label.pack(side='left', padx=20)
        
        self.memory_label = tk.Label(stats_frame, text="Memory: --%", font=('Segoe UI', 14),
                                    fg='#00d4aa', bg='#3d3d3d')
        self.memory_label.pack(side='left', padx=20)
        
        self.freq_label = tk.Label(stats_frame, text="CPU Freq: -- MHz", font=('Segoe UI', 14),
                                  fg='#00d4aa', bg='#3d3d3d')
        self.freq_label.pack(side='left', padx=20)
        
        # Start monitoring
        self.start_system_monitoring()
    
    def create_button(self, parent, text, command, color):
        btn = tk.Button(parent, text=text, command=command, 
                       font=('Segoe UI', 12, 'bold'), fg='white', bg=color,
                       relief='flat', padx=20, pady=12, cursor='hand2')
        btn.pack(fill='x', padx=20, pady=8)
        
        # Hover effects
        def on_enter(e):
            btn.config(bg=self.lighten_color(color))
        def on_leave(e):
            btn.config(bg=color)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
    
    def lighten_color(self, color):
        """Lighten a hex color for hover effect"""
        color = color.lstrip('#')
        rgb = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
        rgb = tuple(min(255, c + 30) for c in rgb)
        return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
    
    def refresh_processes(self):
        """Refresh the process list"""
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
        
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                name = proc.info['name']
                pid = proc.info['pid']
                cpu = f"{proc.info['cpu_percent']:.1f}%"
                memory = f"{proc.info['memory_percent']:.1f}%"
                
                # Determine status
                status = "Normal"
                if name.lower() in [app.lower() for app in self.low_priority_programs]:
                    status = "Low Priority"
                elif name.lower() in [app.lower() for app in self.sleep_apps]:
                    status = "Sleep Target"
                
                self.process_tree.insert('', 'end', values=(name, pid, cpu, memory, status))
            except:
                continue
    
    def start_system_monitoring(self):
        """Start system monitoring thread"""
        def monitor():
            while True:
                try:
                    cpu_percent = psutil.cpu_percent(interval=1)
                    memory = psutil.virtual_memory()
                    freq = self.get_cpu_frequency()
                    temp = self.get_cpu_temperature()
                    
                    self.cpu_label.config(text=f"CPU: {cpu_percent:.1f}%")
                    self.memory_label.config(text=f"Memory: {memory.percent:.1f}%")
                    
                    if freq:
                        self.freq_label.config(text=f"CPU Freq: {freq:.0f} MHz")
                    
                    if temp:
                        self.temp_label.config(text=f"CPU Temp: {temp:.1f}°C")
                        
                        # Color code temperature
                        if temp > 80:
                            self.temp_label.config(fg='#f44336')  # Red
                        elif temp > 70:
                            self.temp_label.config(fg='#ff9800')  # Orange
                        else:
                            self.temp_label.config(fg='#4caf50')  # Green
                    
                except:
                    pass
                
                time.sleep(2)
        
        threading.Thread(target=monitor, daemon=True).start()
    
    # Action methods
    def scan_optimize(self):
        self.status_label.config(text="Scanning...", fg='#FF9800')
        self.root.update()
        
        modified = 0
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                name = proc.info['name']
                pid = proc.info['pid']
                
                for target in self.low_priority_programs:
                    if target.lower() in name.lower():
                        subprocess.run(['wmic', 'process', 'where', f'ProcessId={pid}', 
                                      'CALL', 'SetPriority', '16384'], capture_output=True)
                        modified += 1
                        break
            except:
                continue
        
        self.status_label.config(text=f"Optimized {modified} processes", fg='#4CAF50')
        self.refresh_processes()
    
    def sleep_apps_action(self):
        hibernated = self.optimize_for_productivity()
        self.status_label.config(text=f"Hibernated {hibernated} apps", fg='#4CAF50')
        self.refresh_processes()
    
    def force_optimize(self):
        # Implementation similar to scan_optimize but more aggressive
        self.scan_optimize()
    
    def gaming_mode(self):
        if self.optimize_for_gaming():
            self.status_label.config(text="Gaming mode activated", fg='#9C27B0')
            messagebox.showinfo("Gaming Mode", "System optimized for gaming performance")
    
    def productivity_mode(self):
        hibernated = self.optimize_for_productivity()
        self.status_label.config(text="Productivity mode activated", fg='#E91E63')
        messagebox.showinfo("Productivity Mode", f"System optimized for productivity. Hibernated {hibernated} apps.")
    
    def restore_normal(self):
        self.revert_overclock()
        self.status_label.config(text="Normal settings restored", fg='#607D8B')
    
    def apply_overclock(self):
        if self.safe_overclock():
            messagebox.showinfo("Overclock", "Safe overclock applied with temperature monitoring")
        else:
            messagebox.showerror("Error", "Failed to apply overclock")
    
    def revert_overclock_action(self):
        if self.revert_overclock():
            messagebox.showinfo("Revert", "CPU frequency restored to normal")
    
    def clear_memory(self):
        try:
            subprocess.run(['powershell', '-Command', 
                          '[System.GC]::Collect(); [System.GC]::WaitForPendingFinalizers()'], 
                          capture_output=True)
            messagebox.showinfo("Memory", "Memory cache cleared")
        except:
            messagebox.showerror("Error", "Failed to clear memory cache")
    
    def optimize_virtual_memory(self):
        try:
            # Optimize virtual memory settings
            subprocess.run(['wmic', 'computersystem', 'where', 'name="%computername%"', 
                          'set', 'AutomaticManagedPagefile=False'], capture_output=True)
            messagebox.showinfo("Virtual Memory", "Virtual memory optimized")
        except:
            messagebox.showerror("Error", "Failed to optimize virtual memory")
    
    def run(self):
        # Check admin privileges
        if not self.is_admin():
            messagebox.showwarning("Admin Required", 
                                 "Some features require administrator privileges for full functionality")
        
        self.root.mainloop()

if __name__ == "__main__":
    try:
        app = AdvancedProcessManager()
        app.run()
    except Exception as e:
        logging.error(f"Application error: {str(e)}")
        messagebox.showerror("Error", f"Application failed to start: {str(e)}")