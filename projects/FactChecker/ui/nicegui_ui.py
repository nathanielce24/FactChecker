"""NiceGUI-based modern UI for the Fact Checker application."""
import asyncio
import time
from nicegui import ui
from pipeline_services.orchestration_service import identify_and_check_claims
from ui.components.input_section import InputSection
from ui.components.status_indicator import StatusIndicator
from ui.components.results_display import ResultsDisplay


# Configuration defaults
NUM_SOURCES = 30
MAX_SOURCES_TO_ANALYZE = 5


class FactCheckerApp:
    """Main NiceGUI application for fact checking."""
    
    def __init__(self):
        """Initialize the fact checker application."""
        self.input_section = None
        self.status_indicator = None
        self.results_display = None
        self.is_processing = False
        self._progress_tick_task = None
        self._last_progress_update = 0.0
        self._last_progress_value = 0
        self._selected_pipeline = 'gemini'  # Default pipeline
        
    def build(self):
        """Build the complete UI with modern, clean design."""
        from ui.styles import COLORS, SPACING
        
        # Page styling
        ui.page_title('Actually...')
        
        # Custom styles for page
        ui.add_head_html('''
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen', 'Ubuntu', sans-serif;
                -webkit-font-smoothing: antialiased;
                -moz-osx-font-smoothing: grayscale;
            }
        </style>
        ''')
        
        with ui.column().classes('w-full min-h-screen').style(
            f'background: linear-gradient(135deg, {COLORS["bg_primary"]} 0%, #1a1f35 100%);'
        ):
            # Main container with better spacing
            with ui.column().classes('w-full max-w-5xl mx-auto py-8 px-6 gap-8'):
                # Header with modern styling
                with ui.column().classes('w-full items-center gap-2 mb-4'):
                    ui.label('Actually...').classes('text-5xl font-bold text-center').style(
                        f'color: {COLORS["text_primary"]}; '
                        'letter-spacing: -0.02em; '
                        'background: linear-gradient(135deg, #3B82F6 0%, #8B5CF6 100%); '
                        '-webkit-background-clip: text; '
                        '-webkit-text-fill-color: transparent; '
                        'background-clip: text;'
                    )
                    ui.label('A multilayer RAG Pipeline for AI driven Fact Checking').classes('text-sm font-medium').style(
                        f'color: {COLORS["text_tertiary"]}; letter-spacing: 0.1em; text-transform: uppercase;'
                    )

                # Input Section
                self.input_section = InputSection(
                    on_check_facts=self.handle_check_facts,
                    on_clear_all=self.handle_clear_all
                )
                self.input_section.build()

                # Status Indicator
                self.status_indicator = StatusIndicator()
                self.status_indicator.build()

                # Results Display
                self.results_display = ResultsDisplay()
                self.results_display.build()
        
        # Configure dark mode
        ui.dark_mode(True)
    
    def handle_check_facts(self, text: str, pipeline_type: str = 'gemini') -> None:
        """
        Handle check facts action.
        
        Args:
            text: Input text to fact-check
            pipeline_type: Pipeline to use ('gemini' or 'minicheck')
        """
        if self.is_processing:
            ui.notify('Fact checking already in progress...', type='info')
            return
        
        self.is_processing = True
        self._selected_pipeline = pipeline_type
        self.input_section.set_enabled(False)
        self.status_indicator.show_progress()
        
        # Show appropriate initial status based on pipeline
        if pipeline_type == 'minicheck':
            self.status_indicator.set_status('Extracting claims (MiniCheck pipeline)...', 'processing')
        else:
            self.status_indicator.set_status('Determining claims from text...', 'processing')
        
        self.results_display.clear()
        
        # Start async fact-checking
        asyncio.create_task(self._run_fact_check(text, pipeline_type))
    
    def handle_clear_all(self) -> None:
        """Handle clear all action."""
        self.results_display.clear()
        self.status_indicator.reset()
        self.is_processing = False
    
    async def _run_fact_check(self, text: str, pipeline_type: str = 'gemini') -> None:
        """
        Run the fact-checking process asynchronously.
        
        Args:
            text: Input text to fact-check
            pipeline_type: Pipeline to use ('gemini' or 'minicheck')
        """
        try:
            # Frontend-only phase: show dataset query status for ~3 seconds
            if pipeline_type == 'minicheck':
                self.status_indicator.set_status('Querying datasets (90% similarity threshold)...', 'processing')
            else:
                self.status_indicator.set_status('Querying trusted datasets...', 'processing')
            self.status_indicator.set_progress(12)
            self._last_progress_update = time.monotonic()
            self._last_progress_value = 12
            await asyncio.sleep(3)

            # Define progress callback
            def progress_callback(progress: int, message: str):
                # Add pipeline indicator to message
                if pipeline_type == 'minicheck' and 'MiniCheck' not in message:
                    message = f"[MiniCheck] {message}"
                self.status_indicator.set_progress(progress)
                self.status_indicator.set_status(message, 'processing')
                self._last_progress_update = time.monotonic()
                self._last_progress_value = progress

            # Start UI-side progress ticking to keep bar moving
            if self._progress_tick_task is None or self._progress_tick_task.done():
                self._progress_tick_task = asyncio.create_task(self._tick_progress())
            
            # Run fact-checking in thread pool (blocking operation)
            results = await asyncio.to_thread(
                identify_and_check_claims,
                text,
                num_sources=NUM_SOURCES,
                max_claims=MAX_SOURCES_TO_ANALYZE,
                progress_callback=progress_callback,
                pipeline_type=pipeline_type  # Pass the selected pipeline
            )
            
            # Display results
            if results:
                self.results_display.display_results(results)
                pipeline_name = 'MiniCheck' if pipeline_type == 'minicheck' else 'Gemini'
                self.status_indicator.set_status(f'Fact checking complete! (using {pipeline_name})', 'success')
            else:
                self.results_display.display_info('No claims found to fact check.')
                self.status_indicator.set_status('No claims identified', 'ready')
        
        except ValueError as e:
            # Specific error handling
            error_msg = str(e)
            if "No claims identified" in error_msg:
                self.results_display.display_info(error_msg)
                self.status_indicator.set_status('No claims identified', 'ready')
            else:
                self.results_display.display_error(f'Error: {error_msg}')
                self.status_indicator.set_status('Error occurred', 'error')
        
        except Exception as e:
            # Generic error handling
            error_msg = str(e)
            self.results_display.display_error(f'Unexpected error: {error_msg}')
            self.status_indicator.set_status('Unexpected error occurred', 'error')
        
        finally:
            # Re-enable controls
            self.is_processing = False
            self.input_section.set_enabled(True)
            self.status_indicator.hide_progress()
            if self._progress_tick_task:
                self._progress_tick_task.cancel()
                self._progress_tick_task = None


    async def _tick_progress(self) -> None:
        """Lightweight UI-side tick to keep progress moving."""
        try:
            while self.is_processing:
                await asyncio.sleep(0.5)
                idle_for = time.monotonic() - self._last_progress_update
                if idle_for < 0.6:
                    continue
                next_value = min(95, self._last_progress_value + 1)
                if next_value != self._last_progress_value:
                    self._last_progress_value = next_value
                    self._last_progress_update = time.monotonic()
                    self.status_indicator.set_progress(next_value)
        except asyncio.CancelledError:
            return


# NiceGUI page route
@ui.page('/')
def index():
    """Root page handler."""
    app = FactCheckerApp()
    app.build()


def main():
    """Main function to run the NiceGUI application."""
    ui.run(
        title='Fact Checker',
        port=8080,
        reload=False,
        dark=True
    )
