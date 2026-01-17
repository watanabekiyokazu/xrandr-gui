#!/usr/bin/env python3
"""
xrandr GUI - A graphical frontend for xrandr command
Provides brightness, color temperature control, and profile management
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import subprocess
import json
import os
from pathlib import Path


class XrandrGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("xrandr GUI")
        self.root.geometry("600x500")

        # Configuration directory
        self.config_dir = Path.home() / ".config" / "xrandr-gui"
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.profiles_file = self.config_dir / "profiles.json"

        # Current settings
        self.current_display = None
        self.displays = []
        self.profiles = self.load_profiles()

        self.create_widgets()
        self.refresh_displays()

    def create_widgets(self):
        """Create all GUI widgets"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Display selection
        ttk.Label(main_frame, text="Display:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.display_var = tk.StringVar()
        self.display_combo = ttk.Combobox(main_frame, textvariable=self.display_var, state="readonly", width=30)
        self.display_combo.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        self.display_combo.bind("<<ComboboxSelected>>", self.on_display_selected)

        ttk.Button(main_frame, text="Refresh", command=self.refresh_displays).grid(row=0, column=3, padx=5, pady=5)

        # Separator
        ttk.Separator(main_frame, orient=tk.HORIZONTAL).grid(row=1, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=10)

        # Brightness control
        ttk.Label(main_frame, text="Brightness:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.brightness_var = tk.DoubleVar(value=1.0)
        self.brightness_scale = ttk.Scale(main_frame, from_=0.1, to=2.0, variable=self.brightness_var,
                                         orient=tk.HORIZONTAL, command=self.on_brightness_change)
        self.brightness_scale.grid(row=2, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        self.brightness_label = ttk.Label(main_frame, text="1.0")
        self.brightness_label.grid(row=2, column=3, padx=5, pady=5)

        # Gamma (color temperature) control
        ttk.Label(main_frame, text="Color Temperature:").grid(row=3, column=0, sticky=tk.W, pady=5)

        # Red gamma
        ttk.Label(main_frame, text="Red:").grid(row=4, column=0, sticky=tk.W, pady=2, padx=(20, 0))
        self.gamma_r_var = tk.DoubleVar(value=1.0)
        ttk.Scale(main_frame, from_=0.5, to=1.5, variable=self.gamma_r_var,
                 orient=tk.HORIZONTAL, command=self.on_gamma_change).grid(row=4, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        self.gamma_r_label = ttk.Label(main_frame, text="1.0")
        self.gamma_r_label.grid(row=4, column=3, padx=5, pady=2)

        # Green gamma
        ttk.Label(main_frame, text="Green:").grid(row=5, column=0, sticky=tk.W, pady=2, padx=(20, 0))
        self.gamma_g_var = tk.DoubleVar(value=1.0)
        ttk.Scale(main_frame, from_=0.5, to=1.5, variable=self.gamma_g_var,
                 orient=tk.HORIZONTAL, command=self.on_gamma_change).grid(row=5, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        self.gamma_g_label = ttk.Label(main_frame, text="1.0")
        self.gamma_g_label.grid(row=5, column=3, padx=5, pady=2)

        # Blue gamma
        ttk.Label(main_frame, text="Blue:").grid(row=6, column=0, sticky=tk.W, pady=2, padx=(20, 0))
        self.gamma_b_var = tk.DoubleVar(value=1.0)
        ttk.Scale(main_frame, from_=0.5, to=1.5, variable=self.gamma_b_var,
                 orient=tk.HORIZONTAL, command=self.on_gamma_change).grid(row=6, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        self.gamma_b_label = ttk.Label(main_frame, text="1.0")
        self.gamma_b_label.grid(row=6, column=3, padx=5, pady=2)

        # Preset color temperatures
        ttk.Label(main_frame, text="Presets:").grid(row=7, column=0, sticky=tk.W, pady=5)
        preset_frame = ttk.Frame(main_frame)
        preset_frame.grid(row=7, column=1, columnspan=3, sticky=tk.W, pady=5)

        ttk.Button(preset_frame, text="Warm (3000K)", command=lambda: self.apply_preset(1.0, 0.7, 0.5)).pack(side=tk.LEFT, padx=2)
        ttk.Button(preset_frame, text="Neutral (6500K)", command=lambda: self.apply_preset(1.0, 1.0, 1.0)).pack(side=tk.LEFT, padx=2)
        ttk.Button(preset_frame, text="Cool (9000K)", command=lambda: self.apply_preset(0.8, 0.9, 1.0)).pack(side=tk.LEFT, padx=2)

        # Separator
        ttk.Separator(main_frame, orient=tk.HORIZONTAL).grid(row=8, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=10)

        # Apply button
        ttk.Button(main_frame, text="Apply Settings", command=self.apply_settings).grid(row=9, column=0, columnspan=4, pady=10)

        # Profile management
        ttk.Label(main_frame, text="Profile Management", font=("", 10, "bold")).grid(row=10, column=0, columnspan=4, sticky=tk.W, pady=(10, 5))

        profile_frame = ttk.Frame(main_frame)
        profile_frame.grid(row=11, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=5)

        ttk.Label(profile_frame, text="Profile Name:").pack(side=tk.LEFT, padx=(0, 5))
        self.profile_name_var = tk.StringVar()
        self.profile_entry = ttk.Entry(profile_frame, textvariable=self.profile_name_var, width=20)
        self.profile_entry.pack(side=tk.LEFT, padx=5)

        ttk.Button(profile_frame, text="Save Profile", command=self.save_profile).pack(side=tk.LEFT, padx=5)

        # Profile list
        list_frame = ttk.Frame(main_frame)
        list_frame.grid(row=12, column=0, columnspan=4, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)

        self.profile_listbox = tk.Listbox(list_frame, height=6)
        self.profile_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.profile_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.profile_listbox.config(yscrollcommand=scrollbar.set)

        # Profile buttons
        profile_btn_frame = ttk.Frame(main_frame)
        profile_btn_frame.grid(row=13, column=0, columnspan=4, pady=5)

        ttk.Button(profile_btn_frame, text="Load Profile", command=self.load_profile).pack(side=tk.LEFT, padx=5)
        ttk.Button(profile_btn_frame, text="Delete Profile", command=self.delete_profile).pack(side=tk.LEFT, padx=5)
        ttk.Button(profile_btn_frame, text="Export", command=self.export_profiles).pack(side=tk.LEFT, padx=5)
        ttk.Button(profile_btn_frame, text="Import", command=self.import_profiles).pack(side=tk.LEFT, padx=5)

        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.columnconfigure(2, weight=1)
        main_frame.rowconfigure(12, weight=1)

        # Update profile list
        self.update_profile_list()

    def get_connected_displays(self):
        """Get list of connected displays using xrandr"""
        try:
            result = subprocess.run(['xrandr', '--query'], capture_output=True, text=True, check=True)
            displays = []
            for line in result.stdout.split('\n'):
                if ' connected' in line:
                    display_name = line.split()[0]
                    displays.append(display_name)
            return displays
        except subprocess.CalledProcessError as e:
            messagebox.showerror("Error", f"Failed to get displays: {e}")
            return []
        except FileNotFoundError:
            messagebox.showerror("Error", "xrandr command not found. Please install xrandr.")
            return []

    def refresh_displays(self):
        """Refresh the list of available displays"""
        self.displays = self.get_connected_displays()
        self.display_combo['values'] = self.displays
        if self.displays:
            self.display_combo.current(0)
            self.current_display = self.displays[0]
            self.on_display_selected(None)

    def on_display_selected(self, event):
        """Handle display selection change"""
        self.current_display = self.display_var.get()

    def on_brightness_change(self, value):
        """Update brightness label"""
        brightness = float(value)
        self.brightness_label.config(text=f"{brightness:.2f}")

    def on_gamma_change(self, value):
        """Update gamma labels"""
        self.gamma_r_label.config(text=f"{self.gamma_r_var.get():.2f}")
        self.gamma_g_label.config(text=f"{self.gamma_g_var.get():.2f}")
        self.gamma_b_label.config(text=f"{self.gamma_b_var.get():.2f}")

    def apply_preset(self, r, g, b):
        """Apply preset color temperature"""
        self.gamma_r_var.set(r)
        self.gamma_g_var.set(g)
        self.gamma_b_var.set(b)
        self.on_gamma_change(None)

    def apply_settings(self):
        """Apply brightness and gamma settings to the selected display"""
        if not self.current_display:
            messagebox.showwarning("Warning", "Please select a display first.")
            return

        brightness = self.brightness_var.get()
        gamma_r = self.gamma_r_var.get()
        gamma_g = self.gamma_g_var.get()
        gamma_b = self.gamma_b_var.get()

        try:
            cmd = [
                'xrandr',
                '--output', self.current_display,
                '--brightness', str(brightness),
                '--gamma', f"{gamma_r}:{gamma_g}:{gamma_b}"
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            messagebox.showinfo("Success", "Settings applied successfully!")
        except subprocess.CalledProcessError as e:
            messagebox.showerror("Error", f"Failed to apply settings: {e}")

    def get_current_settings(self):
        """Get current settings as a dictionary"""
        return {
            'display': self.current_display,
            'brightness': self.brightness_var.get(),
            'gamma_r': self.gamma_r_var.get(),
            'gamma_g': self.gamma_g_var.get(),
            'gamma_b': self.gamma_b_var.get()
        }

    def load_profiles(self):
        """Load profiles from file"""
        if self.profiles_file.exists():
            try:
                with open(self.profiles_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load profiles: {e}")
                return {}
        return {}

    def save_profiles_to_file(self):
        """Save profiles to file"""
        try:
            with open(self.profiles_file, 'w') as f:
                json.dump(self.profiles, f, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save profiles: {e}")

    def save_profile(self):
        """Save current settings as a profile"""
        name = self.profile_name_var.get().strip()
        if not name:
            messagebox.showwarning("Warning", "Please enter a profile name.")
            return

        if not self.current_display:
            messagebox.showwarning("Warning", "Please select a display first.")
            return

        self.profiles[name] = self.get_current_settings()
        self.save_profiles_to_file()
        self.update_profile_list()
        self.profile_name_var.set("")
        messagebox.showinfo("Success", f"Profile '{name}' saved successfully!")

    def load_profile(self):
        """Load selected profile"""
        selection = self.profile_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a profile to load.")
            return

        profile_name = self.profile_listbox.get(selection[0])
        if profile_name in self.profiles:
            settings = self.profiles[profile_name]

            # Set display if it exists
            if settings['display'] in self.displays:
                self.display_var.set(settings['display'])
                self.current_display = settings['display']

            # Set values
            self.brightness_var.set(settings['brightness'])
            self.gamma_r_var.set(settings['gamma_r'])
            self.gamma_g_var.set(settings['gamma_g'])
            self.gamma_b_var.set(settings['gamma_b'])

            # Update labels
            self.on_brightness_change(settings['brightness'])
            self.on_gamma_change(None)

            messagebox.showinfo("Success", f"Profile '{profile_name}' loaded successfully!\nClick 'Apply Settings' to activate.")

    def delete_profile(self):
        """Delete selected profile"""
        selection = self.profile_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a profile to delete.")
            return

        profile_name = self.profile_listbox.get(selection[0])
        if messagebox.askyesno("Confirm", f"Delete profile '{profile_name}'?"):
            del self.profiles[profile_name]
            self.save_profiles_to_file()
            self.update_profile_list()
            messagebox.showinfo("Success", f"Profile '{profile_name}' deleted successfully!")

    def update_profile_list(self):
        """Update the profile listbox"""
        self.profile_listbox.delete(0, tk.END)
        for name in sorted(self.profiles.keys()):
            self.profile_listbox.insert(tk.END, name)

    def export_profiles(self):
        """Export profiles to a file"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile="xrandr_profiles.json"
        )
        if filename:
            try:
                with open(filename, 'w') as f:
                    json.dump(self.profiles, f, indent=2)
                messagebox.showinfo("Success", f"Profiles exported to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export profiles: {e}")

    def import_profiles(self):
        """Import profiles from a file"""
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'r') as f:
                    imported = json.load(f)

                # Merge with existing profiles
                self.profiles.update(imported)
                self.save_profiles_to_file()
                self.update_profile_list()
                messagebox.showinfo("Success", f"Profiles imported from {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to import profiles: {e}")


def main():
    root = tk.Tk()
    app = XrandrGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
