"""Simple GUI for the Fact Checker application."""
import tkinter as tk
from tkinter import scrolledtext, ttk
import threading
import json
import time
from pipeline_services.orchestration_service import identify_and_check_claims


class FactCheckerUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Fact Checker")
        self.root.geometry("800x700")
        
        # Configure grid weights for responsive design
        self.root.grid_columnconfigure(0, weight=1)
        
        # Flag to track if progress animation is running
        self.animating_progress = False
        self.progress_animation_id = None
        
        self.create_widgets()
        
    def create_widgets(self):
        # Title
        title_label = tk.Label(
            self.root, 
            text="", 
            font=("Arial", 18, "bold"),
            pady=10
        )
        title_label.grid(row=0, column=0, sticky="ew")
        
        # Set defaults for sources and sources to analyze
        self.num_sources = 30
        self.max_sources_to_analyze = 5
        
        # Input frame
        input_frame = ttk.LabelFrame(self.root, text="Enter Text to Fact Check", padding=10)
        input_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=5)
        input_frame.grid_rowconfigure(0, weight=1)
        input_frame.grid_columnconfigure(0, weight=1)
        
        # Input text area
        self.input_text = scrolledtext.ScrolledText(
            input_frame,
            wrap=tk.WORD,
            height=8,
            font=("Arial", 11)
        )
        self.input_text.grid(row=0, column=0, sticky="nsew")
        
        # Button frame
        button_frame = tk.Frame(self.root)
        button_frame.grid(row=3, column=0, pady=10)
        
        # Check button
        self.check_button = ttk.Button(
            button_frame,
            text="Check Facts",
            command=self.check_facts
        )
        self.check_button.pack(side=tk.LEFT, padx=5)
        
        # Clear button
        clear_button = ttk.Button(
            button_frame,
            text="Clear All",
            command=self.clear_all
        )
        clear_button.pack(side=tk.LEFT, padx=5)
        
        # Progress bar
        self.progress = ttk.Progressbar(
            self.root,
            mode='determinate',
            length=300,
            maximum=100
        )
        self.progress.grid(row=4, column=0, pady=5)
        
        # Status label
        self.status_label = tk.Label(
            self.root,
            text="Ready",
            font=("Arial", 10),
            fg="gray"
        )
        self.status_label.grid(row=5, column=0)
        
        # Output frame
        output_frame = ttk.LabelFrame(self.root, text="Results", padding=10)
        output_frame.grid(row=6, column=0, sticky="nsew", padx=10, pady=5)
        output_frame.grid_rowconfigure(0, weight=1)
        output_frame.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(6, weight=2)
        
        # Output text area
        self.output_text = scrolledtext.ScrolledText(
            output_frame,
            wrap=tk.WORD,
            height=15,
            font=("Arial", 10),
            state=tk.DISABLED
        )
        self.output_text.grid(row=0, column=0, sticky="nsew")
        
        # Configure text tags for colored output
        self.output_text.tag_config("claim", font=("Arial", 11, "bold"), foreground="blue")
        self.output_text.tag_config("verdict", font=("Arial", 10, "bold"))
        self.output_text.tag_config("true", foreground="green")
        self.output_text.tag_config("false", foreground="red")
        self.output_text.tag_config("uncertain", foreground="orange")
        self.output_text.tag_config("source", foreground="gray", font=("Arial", 9))
        
    def check_facts(self):
        """Start fact checking in a separate thread to avoid freezing the UI."""
        text = self.input_text.get("1.0", tk.END).strip()
        
        if not text:
            self.update_status("Please enter some text to fact check.", "red")
            return
        
        num_sources = self.num_sources
        max_sources_to_analyze = self.max_sources_to_analyze
        
        # Disable button and reset progress bar
        self.check_button.config(state=tk.DISABLED)
        self.progress['value'] = 0
        self.update_status("Determining claims from text...", "blue")
        
        # Start progress animation
        self.animating_progress = True
        self.animate_progress()
        
        # Run fact checking in a separate thread
        thread = threading.Thread(target=self.run_fact_check, args=(text, num_sources, max_sources_to_analyze))
        thread.daemon = True
        thread.start()
    
    def animate_progress(self):
        """Smoothly animate the progress bar forward."""
        if not self.animating_progress:
            return
        
        current = self.progress['value']
        # Gradually increase progress, but cap at 95% until completion
        if current < 95:
            # Add a small random increment to make it look more natural
            increment = 0.5 + (current / 100) * 0.3  # Slower increments as we progress
            self.progress['value'] = min(current + increment, 95)
            self.progress_animation_id = self.root.after(200, self.animate_progress)
    
    def run_fact_check(self, text, num_sources, max_sources_to_analyze):
        """Run the fact checking process."""
        try:
            def progress_callback(progress: int, message: str):
                """Update UI with progress information."""
                self.root.after(0, lambda: self.update_progress(progress, message))
            
            results = identify_and_check_claims(text, num_sources=num_sources, max_claims=max_sources_to_analyze, progress_callback=progress_callback)
            self.root.after(0, self.display_results, results)
        except Exception as e:
            message = str(e)
            error_msg = message if message == "No claims identified in text." else f"Error: {message}"
            self.root.after(0, self.display_error, error_msg)
        finally:
            self.root.after(0, self.reset_ui)
    
    def update_progress(self, progress: int, message: str):
        """Update the progress bar and status message."""
        # Use the provided progress value but don't let animation go backward
        current = self.progress['value']
        if progress > current:
            self.progress['value'] = progress
        self.update_status(message, "blue")
            
    def display_results(self, results):
        """Display the fact checking results."""
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete("1.0", tk.END)
        
        if not results:
            self.output_text.insert(tk.END, "No claims found to fact check.\n")
        else:
            for i, (claim, verdict_data) in enumerate(results.items(), 1):
                # Display claim
                self.output_text.insert(tk.END, f"\nClaim {i}: ", "verdict")
                self.output_text.insert(tk.END, f"{claim}\n", "claim")
                
                # Display verdict
                verdict = verdict_data.get('verdict', 'Unknown').upper()
                self.output_text.insert(tk.END, "Verdict: ", "verdict")
                
                tag = "uncertain"
                if "TRUE" in verdict or "SUPPORTED" in verdict:
                    tag = "true"
                elif "FALSE" in verdict or "REFUTED" in verdict:
                    tag = "false"
                
                self.output_text.insert(tk.END, f"{verdict}\n", tag)
                
                # Display summary
                summary = verdict_data.get('summary', 'No summary provided.')
                self.output_text.insert(tk.END, f"\nSummary: {summary}\n\n")
                
                # Display queries
                queries = verdict_data.get('queries', [])
                if queries:
                    self.output_text.insert(tk.END, "Search Queries:\n", "verdict")
                    for query in queries:
                        self.output_text.insert(tk.END, f"  • {query}\n")
                    self.output_text.insert(tk.END, "\n")

                # Display key sources
                key_sources = verdict_data.get('key_sources', [])
                if key_sources:
                    self.output_text.insert(tk.END, "Key Sources:\n", "verdict")
                    for source in key_sources:
                        self.output_text.insert(tk.END, f"  • {source}\n", "source")
                    self.output_text.insert(tk.END, "\n")
                
                # Display limitations
                limitations = verdict_data.get('limitations', [])
                if limitations:
                    self.output_text.insert(tk.END, "Limitations:\n", "verdict")
                    for limitation in limitations:
                        self.output_text.insert(tk.END, f"  • {limitation}\n")
                    self.output_text.insert(tk.END, "\n")
                
                self.output_text.insert(tk.END, "="*80 + "\n")
        
        self.output_text.config(state=tk.DISABLED)
        self.update_status("Fact checking complete!", "green")
        
    def display_error(self, error_msg):
        """Display an error message."""
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, error_msg, "false")
        self.output_text.config(state=tk.DISABLED)
        self.update_status("Error occurred during fact checking.", "red")
        
    def reset_ui(self):
        """Re-enable the button and complete the progress bar."""
        # Stop progress animation
        self.animating_progress = False
        if self.progress_animation_id:
            self.root.after_cancel(self.progress_animation_id)
        
        self.check_button.config(state=tk.NORMAL)
        self.progress['value'] = 100
        
    def clear_all(self):
        """Clear all text fields."""
        self.input_text.delete("1.0", tk.END)
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete("1.0", tk.END)
        self.output_text.config(state=tk.DISABLED)
        self.update_status("Ready", "gray")
        
    def update_status(self, message, color="gray"):
        """Update the status label."""
        self.status_label.config(text=message, fg=color)


def main():
    """Main function to run the UI."""
    root = tk.Tk()
    app = FactCheckerUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
