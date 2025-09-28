#!/usr/bin/env python3
"""
AI-Powered Python Command Terminal
Built for SRMHacksWithCodemate Hackathon

Features:
- Full file system operations (ls, cd, mkdir, rm, pwd)
- Live system monitoring (CPU and memory usage)
- AI-driven natural language command interpreter
- Command history with arrow key navigation
- Tab-based auto-completion
- Enhanced user experience
"""

import os
import sys
import subprocess
import shutil
import glob
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
import psutil
from colorama import init, Fore, Back, Style
import google.generativeai as genai
from datetime import datetime

# Handle readline import for cross-platform compatibility
try:
    import readline
except ImportError:
    try:
        import pyreadline3 as readline
    except ImportError:
        print("Warning: readline functionality not available. Command history and auto-completion will be limited.")
        readline = None

# Initialize colorama for cross-platform colored output
init(autoreset=True)

class AITerminal:
    def __init__(self):
        self.current_dir = os.getcwd()
        self.command_history = []
        self.history_file = os.path.join(os.path.expanduser("~"), ".ai_terminal_history")
        self.load_history()
        self.setup_readline()
        
        # Load configuration first
        self.config = self.load_config()
        
        # AI configuration
        self.ai_enabled = True
        self.gemini_model = None
        self.setup_ai()
        
        # Command registry
        self.commands = {
            'ls': self.list_files,
            'cd': self.change_directory,
            'mkdir': self.make_directory,
            'rm': self.remove_file,
            'pwd': self.print_working_directory,
            'system': self.system_monitor,
            'ai': self.ai_command,
            'help': self.show_help,
            'clear': self.clear_screen,
            'history': self.show_history,
            'exit': self.exit_terminal,
            'find': self.find_files,
            'size': self.show_file_sizes,
            'info': self.show_file_info,
            'weather': self.weather_info,
            'time': self.show_time,
            'joke': self.tell_joke,
            'config': self.show_config,
            'set': self.set_config
        }
        
        # Auto-completion setup
        self.setup_autocompletion()
    
    def load_config(self):
        """Load configuration from file or use defaults"""
        config_file = os.path.join(os.path.expanduser("~"), ".ai_terminal_config.json")
        
        default_config = {
            "file_icons": {
                "directories": "📁",
                "python": "🐍",
                "javascript": "🟨",
                "html": "🌐",
                "css": "🎨",
                "text": "📄",
                "images": "🖼️",
                "executable": "⚡",
                "default": "📄"
            },
            "file_extensions": {
                ".py": "python",
                ".js": "javascript",
                ".html": "html",
                ".htm": "html",
                ".css": "css",
                ".txt": "text",
                ".md": "text",
                ".log": "text",
                ".jpg": "images",
                ".jpeg": "images",
                ".png": "images",
                ".gif": "images",
                ".bmp": "images"
            },
            "special_directories": {
                "desktop": "Desktop",
                "documents": "Documents",
                "downloads": "Downloads",
                "pictures": "Pictures",
                "music": "Music",
                "videos": "Videos"
            },
            "ai_model": "gemini-2.0-flash",
            "max_history": 1000,
            "show_emojis": True
        }
        
        try:
            if os.path.exists(config_file):
                with open(config_file, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    # Merge with defaults
                    for key, value in user_config.items():
                        if key in default_config:
                            if isinstance(value, dict):
                                default_config[key].update(value)
                            else:
                                default_config[key] = value
        except Exception as e:
            print(f"{Fore.YELLOW}Warning: Could not load config file: {e}")
        
        return default_config
    
    def setup_ai(self):
        """Initialize AI client for natural language processing using Google Gemini"""
        try:
            # You can set your Google AI API key here or use environment variable
            api_key = os.getenv('GOOGLE_AI_API_KEY') or os.getenv('GEMINI_API_KEY')
            if api_key:
                genai.configure(api_key=api_key)
                model_name = self.config.get('ai_model', 'gemini-2.0-flash')
                self.gemini_model = genai.GenerativeModel(model_name)
                print(f"{Fore.GREEN}✓ AI features enabled (Google {model_name})")
            else:
                print(f"{Fore.YELLOW}⚠ AI features disabled (no API key found)")
                print(f"{Fore.CYAN}💡 To enable AI: Set GOOGLE_AI_API_KEY environment variable")
                print(f"{Fore.CYAN}   Get free API key at: https://makersuite.google.com/app/apikey")
                self.ai_enabled = False
        except Exception as e:
            print(f"{Fore.RED}✗ AI setup failed: {e}")
            self.ai_enabled = False
    
    def load_history(self):
        """Load command history from file"""
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.command_history = [line.strip() for line in f.readlines()]
        except Exception as e:
            print(f"{Fore.YELLOW}Warning: Could not load history: {e}")
    
    def save_history(self):
        """Save command history to file"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                for command in self.command_history[-1000:]:  # Keep last 1000 commands
                    f.write(command + '\n')
        except Exception as e:
            print(f"{Fore.YELLOW}Warning: Could not save history: {e}")
    
    def setup_readline(self):
        """Setup readline for command history and editing"""
        if readline is None:
            return
        readline.set_history_length(1000)
        for command in self.command_history:
            readline.add_history(command)
    
    def setup_autocompletion(self):
        """Setup tab completion for commands and file paths"""
        if readline is None:
            return
            
        def completer(text, state):
            options = []
            
            # Command completion
            for cmd in self.commands.keys():
                if cmd.startswith(text):
                    options.append(cmd)
            
            # File/directory completion
            if ' ' in text:
                parts = text.split()
                if len(parts) > 0:
                    prefix = parts[-1]
                    dir_path = os.path.dirname(prefix) if os.path.dirname(prefix) else '.'
                    base_name = os.path.basename(prefix)
                    
                    try:
                        for item in os.listdir(dir_path or '.'):
                            if item.startswith(base_name):
                                full_path = os.path.join(dir_path, item) if dir_path != '.' else item
                                if os.path.isdir(full_path):
                                    options.append(full_path + '/')
                                else:
                                    options.append(full_path)
                    except (OSError, PermissionError):
                        pass
            
            if state < len(options):
                return options[state]
            return None
        
        readline.set_completer(completer)
        readline.parse_and_bind("tab: complete")
    
    def display_prompt(self):
        """Display the terminal prompt"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        user = os.getenv('USERNAME', 'user')
        hostname = os.getenv('COMPUTERNAME', 'localhost')
        
        # Truncate path if too long
        display_path = self.current_dir
        if len(display_path) > 50:
            display_path = "..." + display_path[-47:]
        
        prompt = f"{Fore.CYAN}[{timestamp}] {Fore.GREEN}{user}@{hostname}{Fore.RESET}:{Fore.BLUE}{display_path}{Fore.RESET}$ "
        return prompt
    
    def parse_command(self, command: str) -> List[str]:
        """Parse command string into arguments"""
        return command.strip().split()
    
    def execute_command(self, command: str) -> bool:
        """Execute a command and return True if it was handled"""
        if not command.strip():
            return True
        
        # Add to history
        self.command_history.append(command)
        if readline is not None:
            readline.add_history(command)
        
        parts = self.parse_command(command)
        if not parts:
            return True
        
        cmd = parts[0].lower()
        args = parts[1:]
        
        if cmd in self.commands:
            try:
                self.commands[cmd](args)
                return True
            except Exception as e:
                print(f"{Fore.RED}Error executing {cmd}: {e}")
                return True
        else:
            # Try AI interpretation if available
            if self.ai_enabled:
                ai_result = self.interpret_natural_language(command)
                if ai_result:
                    return True
            
            print(f"{Fore.RED}Command not found: {cmd}")
            print(f"Type 'help' for available commands")
            return True
    
    def list_files(self, args: List[str]):
        """List files and directories (ls command)"""
        try:
            path = args[0] if args else self.current_dir
            path = os.path.abspath(path)
            
            if not os.path.exists(path):
                print(f"{Fore.RED}Path does not exist: {path}")
                return
            
            items = os.listdir(path)
            items.sort()
            
            # Show directory info
            print(f"{Fore.CYAN}📁 Contents of: {path}")
            print(f"{Fore.CYAN}{'='*50}")
            
            if not items:
                print(f"{Fore.YELLOW}📭 Directory is empty")
                return
            
            # Count items
            dirs = [item for item in items if os.path.isdir(os.path.join(path, item))]
            files = [item for item in items if os.path.isfile(os.path.join(path, item))]
            
            print(f"{Fore.CYAN}📊 {len(dirs)} directories, {len(files)} files")
            print()
            
            # Color coding with configurable icons
            for item in items:
                item_path = os.path.join(path, item)
                icon = self.get_file_icon(item, item_path)
                color = self.get_file_color(item, item_path)
                
                if self.config.get('show_emojis', True):
                    print(f"{color}{icon} {item}")
                else:
                    print(f"{color}{item}")
                    
        except PermissionError:
            print(f"{Fore.RED}Permission denied: {path}")
        except Exception as e:
            print(f"{Fore.RED}Error listing files: {e}")
    
    def get_file_icon(self, filename: str, filepath: str) -> str:
        """Get appropriate icon for file based on configuration"""
        if os.path.isdir(filepath):
            return self.config['file_icons'].get('directories', '📁')
        
        # Get file extension
        _, ext = os.path.splitext(filename.lower())
        
        # Check if extension is in config
        file_type = self.config['file_extensions'].get(ext, 'default')
        return self.config['file_icons'].get(file_type, self.config['file_icons']['default'])
    
    def get_file_color(self, filename: str, filepath: str) -> str:
        """Get appropriate color for file"""
        if os.path.isdir(filepath):
            return Fore.BLUE
        elif os.access(filepath, os.X_OK):
            return Fore.GREEN
        elif filename.endswith(('.py', '.js', '.html', '.css')):
            return Fore.GREEN
        elif filename.endswith(('.txt', '.md', '.log')):
            return Fore.WHITE
        elif filename.endswith(('.jpg', '.png', '.gif', '.bmp')):
            return Fore.MAGENTA
        else:
            return Fore.WHITE
    
    def change_directory(self, args: List[str]):
        """Change directory (cd command)"""
        if not args:
            # Go to home directory
            new_dir = os.path.expanduser("~")
        else:
            target = args[0]
            
            # Handle special directories from configuration
            special_dirs = self.config.get('special_directories', {})
            target_lower = target.lower().rstrip('/\\')
            
            if target_lower in special_dirs:
                new_dir = os.path.join(os.path.expanduser("~"), special_dirs[target_lower])
            elif target == "..":
                new_dir = os.path.dirname(self.current_dir)
            elif target.startswith("/") or ":" in target:
                new_dir = target
            else:
                new_dir = os.path.join(self.current_dir, target)
        
        try:
            new_dir = os.path.abspath(new_dir)
            if os.path.isdir(new_dir):
                self.current_dir = new_dir
                os.chdir(new_dir)
                print(f"{Fore.GREEN}Changed to: {new_dir}")
            else:
                print(f"{Fore.RED}Directory not found: {new_dir}")
                # Suggest similar directories
                self._suggest_similar_dirs(target)
        except Exception as e:
            print(f"{Fore.RED}Error changing directory: {e}")
    
    def _suggest_similar_dirs(self, target: str):
        """Suggest similar directory names"""
        try:
            current_dirs = [d for d in os.listdir(self.current_dir) if os.path.isdir(os.path.join(self.current_dir, d))]
            if current_dirs:
                print(f"{Fore.CYAN}Available directories: {', '.join(current_dirs[:5])}")
        except:
            pass
    
    def make_directory(self, args: List[str]):
        """Create directory (mkdir command)"""
        if not args:
            print(f"{Fore.RED}Usage: mkdir <directory_name>")
            return
        
        for dir_name in args:
            try:
                dir_path = os.path.join(self.current_dir, dir_name)
                os.makedirs(dir_path, exist_ok=True)
                print(f"{Fore.GREEN}Created directory: {dir_name}")
            except Exception as e:
                print(f"{Fore.RED}Error creating directory {dir_name}: {e}")
    
    def remove_file(self, args: List[str]):
        """Remove file or directory (rm command)"""
        if not args:
            print(f"{Fore.RED}Usage: rm <file_or_directory>")
            return
        
        for item in args:
            try:
                item_path = os.path.join(self.current_dir, item)
                if os.path.isdir(item_path):
                    shutil.rmtree(item_path)
                    print(f"{Fore.GREEN}Removed directory: {item}")
                elif os.path.isfile(item_path):
                    os.remove(item_path)
                    print(f"{Fore.GREEN}Removed file: {item}")
                else:
                    print(f"{Fore.RED}File or directory not found: {item}")
            except Exception as e:
                print(f"{Fore.RED}Error removing {item}: {e}")
    
    def print_working_directory(self, args: List[str]):
        """Print current working directory (pwd command)"""
        print(f"{Fore.CYAN}{self.current_dir}")
    
    def system_monitor(self, args: List[str]):
        """Display system monitoring information"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            
            # Memory usage
            memory = psutil.virtual_memory()
            memory_total = memory.total / (1024**3)  # GB
            memory_used = memory.used / (1024**3)    # GB
            memory_percent = memory.percent
            
            # Disk usage
            disk = psutil.disk_usage('/')
            disk_total = disk.total / (1024**3)  # GB
            disk_used = disk.used / (1024**3)    # GB
            disk_percent = (disk.used / disk.total) * 100
            
            print(f"\n{Fore.CYAN}{'='*50}")
            print(f"{Fore.CYAN}SYSTEM MONITORING")
            print(f"{Fore.CYAN}{'='*50}")
            
            print(f"{Fore.GREEN}CPU Usage: {cpu_percent}% ({cpu_count} cores)")
            print(f"{Fore.GREEN}Memory: {memory_used:.1f}GB / {memory_total:.1f}GB ({memory_percent}%)")
            print(f"{Fore.GREEN}Disk: {disk_used:.1f}GB / {disk_total:.1f}GB ({disk_percent:.1f}%)")
            
            # Process information
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    processes.append(proc.info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            # Sort by CPU usage
            processes.sort(key=lambda x: x['cpu_percent'] or 0, reverse=True)
            
            print(f"\n{Fore.YELLOW}Top 5 processes by CPU usage:")
            for i, proc in enumerate(processes[:5]):
                if proc['cpu_percent'] and proc['cpu_percent'] > 0:
                    print(f"{Fore.WHITE}{i+1}. {proc['name']} (PID: {proc['pid']}) - CPU: {proc['cpu_percent']:.1f}%")
            
            print(f"{Fore.CYAN}{'='*50}\n")
            
        except Exception as e:
            print(f"{Fore.RED}Error getting system information: {e}")
    
    def interpret_natural_language(self, command: str) -> bool:
        """Use AI to interpret natural language commands using Google Gemini"""
        if not self.ai_enabled or not self.gemini_model:
            return False
        
        try:
            prompt = f"""
            Convert this natural language command to a terminal command for Windows:
            "{command}"
            
            Available commands: ls, cd, mkdir, rm, pwd, system, clear, help, history, exit
            
            Important notes:
            - Use 'ls' instead of 'dir' for listing files
            - For desktop: use 'cd ~/Desktop' or 'cd $env:USERPROFILE/Desktop'
            - For listing only directories: use 'ls' and filter visually
            - Use simple commands without complex flags
            
            Respond with only the terminal command, nothing else.
            If the command cannot be converted, respond with "ERROR".
            """
            
            response = self.gemini_model.generate_content(prompt)
            ai_command = response.text.strip()
            
            if ai_command != "ERROR" and ai_command:
                print(f"{Fore.MAGENTA}🤖 Gemini interpreted: {ai_command}")
                return self.execute_command(ai_command)
            
        except Exception as e:
            print(f"{Fore.YELLOW}AI interpretation failed: {e}")
        
        return False
    
    def ai_command(self, args: List[str]):
        """Direct AI command interface"""
        if not self.ai_enabled:
            print(f"{Fore.RED}AI features are not available")
            return
        
        if not args:
            print(f"{Fore.RED}Usage: ai <natural language command>")
            return
        
        command = " ".join(args)
        self.interpret_natural_language(command)
    
    def show_help(self, args: List[str]):
        """Show help information"""
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}AI-POWERED PYTHON COMMAND TERMINAL")
        print(f"{Fore.CYAN}{'='*60}")
        print(f"{Fore.GREEN}Built for SRMHacksWithCodemate Hackathon")
        print(f"{Fore.CYAN}{'='*60}\n")
        
        print(f"{Fore.YELLOW}FILE SYSTEM COMMANDS:")
        print(f"{Fore.WHITE}  ls [path]          - List files and directories")
        print(f"{Fore.WHITE}  cd [path]          - Change directory")
        print(f"{Fore.WHITE}  mkdir <name>       - Create directory")
        print(f"{Fore.WHITE}  rm <name>          - Remove file or directory")
        print(f"{Fore.WHITE}  pwd                - Print working directory")
        
        print(f"\n{Fore.YELLOW}SYSTEM COMMANDS:")
        print(f"{Fore.WHITE}  system             - Show system monitoring (CPU, memory, processes)")
        
        print(f"\n{Fore.YELLOW}AI COMMANDS (Google Gemini):")
        print(f"{Fore.WHITE}  ai <command>       - Use AI to interpret natural language")
        print(f"{Fore.WHITE}  Example: ai 'create a folder named documents'")
        print(f"{Fore.CYAN}  💡 Get free API key: https://makersuite.google.com/app/apikey")
        
        print(f"\n{Fore.YELLOW}UTILITY COMMANDS:")
        print(f"{Fore.WHITE}  help               - Show this help message")
        print(f"{Fore.WHITE}  clear              - Clear the screen")
        print(f"{Fore.WHITE}  history            - Show command history")
        print(f"{Fore.WHITE}  exit               - Exit the terminal")
        
        print(f"\n{Fore.YELLOW}ADVANCED COMMANDS:")
        print(f"{Fore.WHITE}  find <pattern>     - Search for files by name or extension")
        print(f"{Fore.WHITE}  size               - Show file sizes in current directory")
        print(f"{Fore.WHITE}  info <file>        - Show detailed file information")
        print(f"{Fore.WHITE}  time               - Show current time and date")
        print(f"{Fore.WHITE}  weather [location] - Show weather information (AI-generated)")
        print(f"{Fore.WHITE}  joke               - Tell a programming joke (AI-generated)")
        
        print(f"\n{Fore.YELLOW}CONFIGURATION COMMANDS:")
        print(f"{Fore.WHITE}  config             - Show current configuration")
        print(f"{Fore.WHITE}  set <key> <value>  - Set configuration value")
        print(f"{Fore.WHITE}  Example: set ai_model gemini-1.5-flash")
        print(f"{Fore.WHITE}  Example: set show_emojis false")
        
        print(f"\n{Fore.YELLOW}FEATURES:")
        print(f"{Fore.WHITE}  • Command history (use ↑/↓ arrow keys)")
        print(f"{Fore.WHITE}  • Tab completion for commands and file paths")
        print(f"{Fore.WHITE}  • AI-powered natural language interpretation (Google Gemini)")
        print(f"{Fore.WHITE}  • Real-time system monitoring")
        print(f"{Fore.WHITE}  • Color-coded output")
        
        print(f"\n{Fore.CYAN}{'='*60}\n")
    
    def clear_screen(self, args: List[str]):
        """Clear the screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def show_history(self, args: List[str]):
        """Show command history"""
        print(f"\n{Fore.CYAN}Command History:")
        print(f"{Fore.CYAN}{'-'*30}")
        for i, cmd in enumerate(self.command_history[-20:], 1):  # Show last 20 commands
            print(f"{Fore.WHITE}{i:3d}. {cmd}")
        print()
    
    def find_files(self, args: List[str]):
        """Find files by name or extension"""
        if not args:
            print(f"{Fore.RED}Usage: find <pattern>")
            print(f"{Fore.CYAN}Examples: find *.py, find test, find .txt")
            return
        
        pattern = args[0]
        found_files = []
        
        try:
            for root, dirs, files in os.walk(self.current_dir):
                for file in files:
                    if pattern in file or file.endswith(pattern.replace('*', '')):
                        found_files.append(os.path.join(root, file))
            
            if found_files:
                print(f"{Fore.GREEN}🔍 Found {len(found_files)} files matching '{pattern}':")
                for file in found_files[:20]:  # Limit to first 20 results
                    print(f"{Fore.WHITE}  📄 {file}")
                if len(found_files) > 20:
                    print(f"{Fore.YELLOW}  ... and {len(found_files) - 20} more files")
            else:
                print(f"{Fore.YELLOW}🔍 No files found matching '{pattern}'")
                
        except Exception as e:
            print(f"{Fore.RED}Error searching files: {e}")
    
    def show_file_sizes(self, args: List[str]):
        """Show file sizes in current directory"""
        try:
            items = os.listdir(self.current_dir)
            file_sizes = []
            
            for item in items:
                item_path = os.path.join(self.current_dir, item)
                if os.path.isfile(item_path):
                    size = os.path.getsize(item_path)
                    file_sizes.append((item, size))
            
            if file_sizes:
                print(f"{Fore.CYAN}📊 File sizes in {self.current_dir}:")
                print(f"{Fore.CYAN}{'='*50}")
                
                # Sort by size (largest first)
                file_sizes.sort(key=lambda x: x[1], reverse=True)
                
                for name, size in file_sizes:
                    if size > 1024 * 1024:  # MB
                        size_str = f"{size / (1024 * 1024):.1f} MB"
                    elif size > 1024:  # KB
                        size_str = f"{size / 1024:.1f} KB"
                    else:
                        size_str = f"{size} bytes"
                    
                    print(f"{Fore.WHITE}📄 {name:<30} {Fore.CYAN}{size_str:>10}")
            else:
                print(f"{Fore.YELLOW}📭 No files found in current directory")
                
        except Exception as e:
            print(f"{Fore.RED}Error getting file sizes: {e}")
    
    def show_file_info(self, args: List[str]):
        """Show detailed information about a file"""
        if not args:
            print(f"{Fore.RED}Usage: info <filename>")
            return
        
        filename = args[0]
        filepath = os.path.join(self.current_dir, filename)
        
        try:
            if not os.path.exists(filepath):
                print(f"{Fore.RED}File not found: {filename}")
                return
            
            stat = os.stat(filepath)
            size = stat.st_size
            
            print(f"{Fore.CYAN}📄 File Information: {filename}")
            print(f"{Fore.CYAN}{'='*40}")
            print(f"{Fore.WHITE}📁 Path: {filepath}")
            print(f"{Fore.WHITE}📏 Size: {size} bytes")
            
            if size > 1024 * 1024:
                print(f"{Fore.WHITE}📏 Size: {size / (1024 * 1024):.2f} MB")
            elif size > 1024:
                print(f"{Fore.WHITE}📏 Size: {size / 1024:.2f} KB")
            
            print(f"{Fore.WHITE}📅 Created: {datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"{Fore.WHITE}📅 Modified: {datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"{Fore.WHITE}🔒 Readable: {'Yes' if os.access(filepath, os.R_OK) else 'No'}")
            print(f"{Fore.WHITE}✏️  Writable: {'Yes' if os.access(filepath, os.W_OK) else 'No'}")
            print(f"{Fore.WHITE}⚡ Executable: {'Yes' if os.access(filepath, os.X_OK) else 'No'}")
            
        except Exception as e:
            print(f"{Fore.RED}Error getting file info: {e}")
    
    def weather_info(self, args: List[str]):
        """Show weather information using AI"""
        if not self.ai_enabled or not self.gemini_model:
            print(f"{Fore.RED}AI features are not available for weather information")
            return
        
        try:
            # Get location from user or use default
            location = " ".join(args) if args else "current location"
            
            prompt = f"Provide current weather information for {location}. Include temperature, condition, wind, and humidity. Format it nicely for a terminal display."
            response = self.gemini_model.generate_content(prompt)
            weather_info = response.text.strip()
            
            print(f"{Fore.CYAN}🌤️  Weather Information for {location}")
            print(f"{Fore.CYAN}{'='*50}")
            print(f"{Fore.YELLOW}{weather_info}")
            print(f"{Fore.CYAN}💡 Note: Weather data provided by AI based on general knowledge")
            
        except Exception as e:
            print(f"{Fore.RED}Error getting weather information: {e}")
            print(f"{Fore.YELLOW}Weather service temporarily unavailable")
    
    def show_time(self, args: List[str]):
        """Show current time and date"""
        now = datetime.now()
        print(f"{Fore.CYAN}🕐 Current Time & Date")
        print(f"{Fore.CYAN}{'='*30}")
        print(f"{Fore.WHITE}📅 Date: {now.strftime('%A, %B %d, %Y')}")
        print(f"{Fore.WHITE}🕐 Time: {now.strftime('%H:%M:%S')}")
        print(f"{Fore.WHITE}🌍 Timezone: {now.strftime('%Z')}")
        print(f"{Fore.WHITE}📊 Timestamp: {int(now.timestamp())}")
    
    def tell_joke(self, args: List[str]):
        """Tell a programming joke using AI"""
        if not self.ai_enabled or not self.gemini_model:
            print(f"{Fore.RED}AI features are not available for joke generation")
            return
        
        try:
            prompt = "Tell me a short, funny programming joke in one line. Make it clean and appropriate for a professional setting."
            response = self.gemini_model.generate_content(prompt)
            joke = response.text.strip()
            
            print(f"{Fore.CYAN}😄 AI-Generated Programming Joke:")
            print(f"{Fore.YELLOW}{joke}")
            
        except Exception as e:
            print(f"{Fore.RED}Error generating joke: {e}")
            print(f"{Fore.YELLOW}Here's a fallback: Why do programmers prefer dark mode? Because light attracts bugs! 🐛")
    
    def show_config(self, args: List[str]):
        """Show current configuration"""
        print(f"{Fore.CYAN}⚙️  Terminal Configuration")
        print(f"{Fore.CYAN}{'='*40}")
        
        for section, settings in self.config.items():
            print(f"\n{Fore.YELLOW}{section.upper()}:")
            if isinstance(settings, dict):
                for key, value in settings.items():
                    print(f"  {Fore.WHITE}{key}: {Fore.GREEN}{value}")
            else:
                print(f"  {Fore.WHITE}{section}: {Fore.GREEN}{settings}")
        
        print(f"\n{Fore.CYAN}💡 Use 'set <key> <value>' to modify settings")
        print(f"{Fore.CYAN}💡 Config file: {os.path.join(os.path.expanduser('~'), '.ai_terminal_config.json')}")
    
    def set_config(self, args: List[str]):
        """Set configuration value"""
        if len(args) < 2:
            print(f"{Fore.RED}Usage: set <key> <value>")
            print(f"{Fore.CYAN}Example: set ai_model gemini-1.5-flash")
            print(f"{Fore.CYAN}Example: set show_emojis false")
            return
        
        key = args[0]
        value = args[1]
        
        # Convert value to appropriate type
        if value.lower() in ['true', 'false']:
            value = value.lower() == 'true'
        elif value.isdigit():
            value = int(value)
        
        # Update config
        if '.' in key:
            # Nested key like file_icons.python
            parts = key.split('.')
            if len(parts) == 2:
                section, subkey = parts
                if section in self.config and isinstance(self.config[section], dict):
                    self.config[section][subkey] = value
                    print(f"{Fore.GREEN}✓ Set {key} = {value}")
                else:
                    print(f"{Fore.RED}Invalid nested key: {key}")
            else:
                print(f"{Fore.RED}Invalid key format: {key}")
        else:
            self.config[key] = value
            print(f"{Fore.GREEN}✓ Set {key} = {value}")
        
        # Save config to file
        self.save_config()
    
    def save_config(self):
        """Save configuration to file"""
        config_file = os.path.join(os.path.expanduser("~"), ".ai_terminal_config.json")
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"{Fore.YELLOW}Warning: Could not save config: {e}")
    
    def exit_terminal(self, args: List[str]):
        """Exit the terminal"""
        print(f"{Fore.GREEN}Goodbye! Thanks for using AI Terminal!")
        self.save_history()
        sys.exit(0)
    
    def run(self):
        """Main terminal loop"""
        print(f"{Fore.CYAN}Welcome to AI-Powered Python Command Terminal!")
        print(f"{Fore.CYAN}Type 'help' for available commands or 'exit' to quit.\n")
        
        try:
            while True:
                try:
                    command = input(self.display_prompt())
                    self.execute_command(command)
                except KeyboardInterrupt:
                    print(f"\n{Fore.YELLOW}Use 'exit' to quit the terminal")
                except EOFError:
                    self.exit_terminal([])
        except Exception as e:
            print(f"{Fore.RED}Fatal error: {e}")
        finally:
            self.save_history()

def main():
    """Main entry point"""
    terminal = AITerminal()
    terminal.run()

if __name__ == "__main__":
    main()
