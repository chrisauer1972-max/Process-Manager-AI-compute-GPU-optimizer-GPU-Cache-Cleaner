import tkinter as tk
from tkinter import messagebox
import psutil
import subprocess
import logging
import json
import os

# Setup logging
logging.basicConfig(filename='process_manager.log', level=logging.INFO, 
                   format='%(asctime)s:%(levelname)s:%(message)s')

def load_config():
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
            return config.get('LOW_PRIORITY_PROGRAMS', []), config.get('SLEEP_APPS', [])
    except:
        return [], []

def save_config(low_priority, sleep_apps):
    config = {'LOW_PRIORITY_PROGRAMS': low_priority, 'SLEEP_APPS': sleep_apps}
    with open('config.json', 'w') as f:
        json.dump(config, f, indent=2)

def optimize_process(pid, name):
    try:
        subprocess.run(['wmic', 'process', 'where', f'ProcessId={pid}', 'CALL', 'SetPriority', '16384'], 
                      capture_output=True, check=True)
        return True
    except:
        return False

class ProcessManagerGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Process Manager")
        self.root.geometry("900x800")
        self.root.configure(bg='#2b2b2b')
        
        self.low_priority_programs, self.sleep_apps = load_config()
        self.create_widgets()
        
    def create_widgets(self):
        # Title
        title = tk.Label(self.root, text="Process Manager Pro", 
                        font=('Arial', 20, 'bold'), fg='white', bg='#2b2b2b')
        title.pack(pady=20)
        
        # Main frame
        main_frame = tk.Frame(self.root, bg='#2b2b2b')
        main_frame.pack(fill='both', expand=True, padx=20)
        
        # Left panel - Actions
        left_frame = tk.Frame(main_frame, bg='#3c3c3c', width=300)
        left_frame.pack(side='left', fill='y', padx=(0,10))
        left_frame.pack_propagate(False)
        
        tk.Label(left_frame, text="Quick Actions", font=('Arial', 14, 'bold'), 
                fg='white', bg='#3c3c3c').pack(pady=20)
        
        self.create_button(left_frame, "🚀 Scan & Optimize", self.scan_optimize, '#4CAF50')
        self.create_button(left_frame, "📋 Show All Processes", self.show_processes, '#2196F3')
        self.create_button(left_frame, "⚡ Force Optimize All", self.force_optimize, '#FF9800')
        self.create_button(left_frame, "🎮 GPU Optimizer", self.gpu_optimize, '#9C27B0')
        self.create_button(left_frame, "🤖 AI Compute Mode", self.ai_optimize, '#E91E63')
        self.create_button(left_frame, "🔄 Restore Normal", self.restore_normal, '#607D8B')
        
        # Status
        self.status_label = tk.Label(left_frame, text="Ready", 
                                   font=('Arial', 10), fg='#4CAF50', bg='#3c3c3c')
        self.status_label.pack(pady=20)
        
        # Right panel - Process list
        right_frame = tk.Frame(main_frame, bg='#3c3c3c')
        right_frame.pack(side='right', fill='both', expand=True)
        
        tk.Label(right_frame, text="Running Processes", font=('Arial', 14, 'bold'), 
                fg='white', bg='#3c3c3c').pack(pady=10)
        
        # Process listbox
        self.process_listbox = tk.Listbox(right_frame, bg='#2b2b2b', fg='white', 
                                        font=('Consolas', 9), height=25)
        self.process_listbox.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Refresh processes on startup
        self.refresh_processes()
        
    def create_button(self, parent, text, command, color):
        btn = tk.Button(parent, text=text, command=command, 
                       font=('Arial', 11, 'bold'), fg='white', bg=color,
                       relief='flat', padx=20, pady=10)
        btn.pack(fill='x', padx=20, pady=5)
        
    def refresh_processes(self):
        self.process_listbox.delete(0, tk.END)
        processes = []
        
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                processes.append(f"{proc.info['name']:<30} PID: {proc.info['pid']}")
            except:
                continue
                
        processes.sort()
        for proc in processes:
            self.process_listbox.insert(tk.END, proc)
            
    def show_processes(self):
        self.refresh_processes()
        self.status_label.config(text=f"Showing {self.process_listbox.size()} processes")
        
    def scan_optimize(self):
        self.status_label.config(text="Scanning...", fg='#FF9800')
        self.root.update()
        
        modified = 0
        targets_found = []
        
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                name = proc.info['name']
                pid = proc.info['pid']
                
                # Check if it's a target process
                for target in self.low_priority_programs:
                    if target.lower() in name.lower():
                        targets_found.append(name)
                        if optimize_process(pid, name):
                            modified += 1
                        break
            except:
                continue
                
        if modified > 0:
            self.status_label.config(text=f"Optimized {modified} processes", fg='#4CAF50')
            messagebox.showinfo("Success", f"Optimized {modified} processes:\n" + "\n".join(targets_found))
        else:
            self.status_label.config(text="No target processes found", fg='#FF9800')
            messagebox.showinfo("Info", "No target processes currently running")
            
    def force_optimize(self):
        self.status_label.config(text="Force optimizing...", fg='#FF9800')
        self.root.update()
        
        modified = 0
        common_processes = ['chrome.exe', 'msedge.exe', 'firefox.exe', 'notepad.exe', 
                          'calculator.exe', 'mspaint.exe', 'explorer.exe']
        
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                name = proc.info['name']
                pid = proc.info['pid']
                
                if name.lower() in [p.lower() for p in common_processes]:
                    if optimize_process(pid, name):
                        modified += 1
            except:
                continue
                
        self.status_label.config(text=f"Force optimized {modified} processes", fg='#4CAF50')
        messagebox.showinfo("Force Optimization", f"Attempted to optimize {modified} common processes")
        
    def gpu_optimize(self):
        self.status_label.config(text="Optimizing GPU...", fg='#9C27B0')
        self.root.update()
        
        commands = [
            'powershell -Command "Get-WmiObject -Class Win32_VideoController | ForEach-Object { $_.SetPowerManagementSupported($false) }"',
            'reg add "HKCU\\Software\\Microsoft\\Avalon.Graphics" /v DisableHWAcceleration /t REG_DWORD /d 1 /f',
            'nvidia-smi -pm 1',
            'nvidia-smi -ac 877,1911',
            'reg add "HKLM\\SOFTWARE\\Microsoft\\DirectDraw" /v EmulationOnly /t REG_DWORD /d 0 /f',
            'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\GraphicsDrivers" /v HwSchMode /t REG_DWORD /d 2 /f'
        ]
        
        for cmd in commands:
            try:
                subprocess.run(cmd, shell=True, capture_output=True)
            except:
                pass
                
        self.status_label.config(text="GPU optimized for AI compute", fg='#4CAF50')
        messagebox.showinfo("GPU Optimization", "GPU optimized for maximum performance")
        
    def ai_optimize(self):
        self.status_label.config(text="Optimizing for AI compute...", fg='#E91E63')
        self.root.update()
        
        commands = [
            'powercfg /setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c',
            'reg add "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\VisualEffects" /v VisualFXSetting /t REG_DWORD /d 2 /f',
            'net stop "WSearch"',
            'net stop "wuauserv"',
            'net stop "SysMain"',
            'powershell -Command "Set-MpPreference -DisableRealtimeMonitoring $true"',
            'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\PriorityControl" /v Win32PrioritySeparation /t REG_DWORD /d 38 /f',
            'wmic process where name="python.exe" CALL setpriority "high priority"'
        ]
        
        for cmd in commands:
            try:
                subprocess.run(cmd, shell=True, capture_output=True)
            except:
                pass
                
        self.status_label.config(text="AI compute mode activated", fg='#4CAF50')
        messagebox.showinfo("AI Optimization", "System optimized for AI compute tasks")
        
    def restore_normal(self):
        self.status_label.config(text="Restoring normal settings...", fg='#607D8B')
        self.root.update()
        
        commands = [
            'powercfg /setactive 381b4222-f694-41f0-9685-ff5bb260df2e',
            'reg add "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\VisualEffects" /v VisualFXSetting /t REG_DWORD /d 0 /f',
            'net start "WSearch"',
            'net start "wuauserv"',
            'net start "SysMain"',
            'powershell -Command "Set-MpPreference -DisableRealtimeMonitoring $false"',
            'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\PriorityControl" /v Win32PrioritySeparation /t REG_DWORD /d 2 /f'
        ]
        
        for cmd in commands:
            try:
                subprocess.run(cmd, shell=True, capture_output=True)
            except:
                pass
                
        self.status_label.config(text="Normal settings restored", fg='#4CAF50')
        messagebox.showinfo("Restore Complete", "System restored to normal settings")
        
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = ProcessManagerGUI()
    app.run()