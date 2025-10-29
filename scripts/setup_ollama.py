#!/usr/bin/env python3
"""
Ollama Setup Helper Script

Checks if Ollama is installed and configured correctly.
"""
from __future__ import annotations

import os
import sys
import subprocess
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

try:
    import httpx
except ImportError:
    print("⚠️  httpx not installed. Installing...")
    subprocess.run([sys.executable, "-m", "pip", "install", "httpx"], check=False)
    import httpx

try:
    from langchain_ollama import ChatOllama
    print("✅ langchain-ollama is installed")
except ImportError:
    print("⚠️  langchain-ollama not installed. Installing...")
    subprocess.run([sys.executable, "-m", "pip", "install", "langchain-ollama"], check=False)
    from langchain_ollama import ChatOllama


def check_ollama_installed() -> bool:
    """Check if Ollama command is available."""
    try:
        result = subprocess.run(
            ["ollama", "--version"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            print(f"✅ Ollama is installed: {result.stdout.strip()}")
            return True
        return False
    except (FileNotFoundError, subprocess.TimeoutExpired):
        print("❌ Ollama is not installed")
        print("\n📥 Install Ollama:")
        print("   macOS:  brew install ollama")
        print("   Linux:  curl -fsSL https://ollama.ai/install.sh | sh")
        print("   Windows: Download from https://ollama.ai/download")
        return False


def check_ollama_running() -> bool:
    """Check if Ollama server is running."""
    try:
        response = httpx.get("http://localhost:11434/api/tags", timeout=2)
        if response.status_code == 200:
            print("✅ Ollama server is running")
            return True
    except Exception:
        pass
    
    print("❌ Ollama server is not running")
    print("\n🔧 Start Ollama server:")
    print("   ollama serve")
    print("\n   (Run this in a separate terminal)")
    return False


def check_models() -> list[str]:
    """Check available Ollama models."""
    try:
        response = httpx.get("http://localhost:11434/api/tags", timeout=2)
        if response.status_code == 200:
            data = response.json()
            models = [model.get("name", "") for model in data.get("models", [])]
            if models:
                print(f"✅ Available models: {', '.join(models)}")
                return models
            else:
                print("⚠️  No models installed")
                return []
    except Exception as e:
        print(f"❌ Error checking models: {e}")
        return []
    
    return []


def recommend_model() -> str:
    """Recommend a model based on available ones."""
    models = check_models()
    recommended = ["llama3.2", "phi3", "mistral", "llama3"]
    
    for model in recommended:
        if any(model in m for m in models):
            return model
    
    return recommended[0]  # Default to llama3.2


def test_ollama_connection(model: str = "llama3.2") -> bool:
    """Test if we can actually use Ollama for inference."""
    try:
        print(f"\n🧪 Testing Ollama with model: {model}")
        llm = ChatOllama(model=model, base_url="http://localhost:11434")
        response = llm.invoke("Say 'Hello' if you can hear me.")
        print(f"✅ Ollama test successful: {response.content[:50]}...")
        return True
    except Exception as e:
        print(f"❌ Ollama test failed: {e}")
        print("\nPossible issues:")
        print("  1. Model not installed - run: ollama pull llama3.2")
        print("  2. Ollama server not running - run: ollama serve")
        return False


def update_env_file(model: str) -> None:
    """Update .env file with Ollama configuration."""
    env_file = Path(".env")
    env_content = ""
    
    if env_file.exists():
        env_content = env_file.read_text()
    
    # Update or add LLM_BACKEND
    if "LLM_BACKEND=" in env_content:
        lines = env_content.split("\n")
        lines = [line for line in lines if not line.startswith("LLM_BACKEND=")]
        env_content = "\n".join(lines)
    
    if "OLLAMA_MODEL=" in env_content:
        lines = env_content.split("\n")
        lines = [line for line in lines if not line.startswith("OLLAMA_MODEL=")]
        env_content = "\n".join(lines)
    
    env_content += f"\nLLM_BACKEND=ollama\n"
    env_content += f"OLLAMA_MODEL={model}\n"
    env_content += f"OLLAMA_BASE_URL=http://localhost:11434\n"
    
    env_file.write_text(env_content.strip() + "\n")
    print(f"✅ Updated .env file with Ollama configuration")


def main() -> None:
    """Main setup routine."""
    print("🤖 Ollama Setup for SupportAI Agent\n")
    print("=" * 50)
    
    # Check installation
    if not check_ollama_installed():
        return
    
    # Check if running
    if not check_ollama_running():
        return
    
    # Check models
    models = check_models()
    if not models:
        print("\n📥 Install a model:")
        print("   ollama pull llama3.2")
        print("   (or: ollama pull phi3 for a smaller model)")
        return
    
    # Recommend and test
    recommended = recommend_model()
    print(f"\n💡 Recommended model: {recommended}")
    
    if test_ollama_connection(recommended):
        print("\n🎉 Ollama is ready to use!")
        
        # Update .env
        update_choice = input("\n📝 Update .env file to use Ollama? (y/n): ").strip().lower()
        if update_choice == 'y':
            update_env_file(recommended)
            print("\n✅ Setup complete! Restart your Streamlit app to use Ollama.")
        else:
            print("\n📝 Add these to your .env file:")
            print(f"   LLM_BACKEND=ollama")
            print(f"   OLLAMA_MODEL={recommended}")
            print(f"   OLLAMA_BASE_URL=http://localhost:11434")
    else:
        print("\n⚠️  Please fix the issues above and try again.")


if __name__ == "__main__":
    main()

