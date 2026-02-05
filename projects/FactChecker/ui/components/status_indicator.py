"""Status indicator component showing progress and status messages."""
from nicegui import ui
from ui.styles import STATUS_COLORS


class StatusIndicator:
    """Component for displaying progress and status information."""
    
    def __init__(self):
        """Initialize the status indicator."""
        self.status_label = None
        self.progress_bar = None
        self.status_color = 'ready'
        self.progress_value = 0
        
    def build(self) -> 'StatusIndicator':
        """Build and return the status indicator component with modern design."""
        from ui.styles import COLORS, BORDER_RADIUS, SPACING
        
        with ui.card().classes('w-full').style(
            f'background-color: {COLORS["bg_secondary"]}; '
            f'border: 1px solid {COLORS["border"]}; '
            f'border-radius: {BORDER_RADIUS["lg"]}; '
            f'padding: {SPACING["lg"]}; '
            'box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);'
        ):
            with ui.column().classes('w-full gap-4'):
                # Status row with icon
                with ui.row().classes('w-full items-center gap-3'):
                    self.status_icon = ui.icon('pending', size='20px')
                    self.status_label = ui.label('Ready to check facts').classes('text-sm font-medium flex-1')
                
                # Progress bar
                self.progress_bar = ui.linear_progress(
                    value=0
                ).classes('w-full').style(
                    f'height: 6px; '
                    f'border-radius: {BORDER_RADIUS["sm"]}; '
                    'transition: opacity 0.3s ease;'
                )
                self.progress_bar.set_visibility(False)
                
                # Initialize status color after all components are created
                self._update_status_color('ready')
        
        return self
    
    def set_progress(self, value: int) -> None:
        """
        Set progress bar value.
        
        Args:
            value: Progress value 0-100
        """
        self.progress_value = max(0, min(100, value))
        self.progress_bar.value = self.progress_value / 100
        if self.progress_value > 0:
            self.progress_bar.set_visibility(True)
    
    def set_status(self, message: str, status_type: str = 'processing') -> None:
        """
        Set status message and type.
        
        Args:
            message: Status message to display
            status_type: Type of status (ready, processing, success, error)
        """
        self.status_label.set_text(message)
        self._update_status_color(status_type)
    
    def _update_status_color(self, status_type: str) -> None:
        """Update the status label and icon color based on type."""
        from ui.styles import COLORS
        
        color = STATUS_COLORS.get(status_type, STATUS_COLORS['ready'])
        icon_map = {
            'ready': 'check_circle',
            'processing': 'sync',
            'success': 'check_circle',
            'error': 'error'
        }
        
        icon_name = icon_map.get(status_type, 'pending')
        self.status_icon.name = icon_name
        self.status_icon.style(f'color: {color};')
        self.status_label.style(f'color: {COLORS["text_secondary"]}; font-weight: 500;')
        self.status_color = status_type
        
        # Update progress bar color
        if hasattr(self, 'progress_bar'):
            self.progress_bar.style(
                f'--q-primary: {color}; '
                'background-color: rgba(255, 255, 255, 0.1);'
            )
    
    def show_progress(self) -> None:
        """Show the progress bar."""
        self.progress_bar.set_visibility(True)
    
    def hide_progress(self) -> None:
        """Hide the progress bar."""
        self.progress_bar.set_visibility(False)
        self.progress_value = 0
        self.progress_bar.value = 0
    
    def reset(self) -> None:
        """Reset status to ready state."""
        self.set_status('Ready', 'ready')
        self.hide_progress()
