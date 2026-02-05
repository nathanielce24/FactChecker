"""Prompt loading utilities."""
import os
import yaml


def load_prompt(prompt_name: str) -> str:
    prompt_path = os.path.join(os.path.dirname(__file__), '..', 'prompts', f'{prompt_name}.yaml')
    with open(prompt_path, 'r') as f:
        data = yaml.safe_load(f)
    return data.get('template', '')
