"""Check whether EnhancedChatbotInterface is importable and instantiable."""
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

def main():
    try:
        from src.ui.gradio_interface import ChatbotInterface
        ci = ChatbotInterface(None)
        print('Enhanced available:', bool(ci.impl))
        if not ci.impl:
            try:
                from src.ui.EnhancedChatbotInterface import EnhancedChatbotInterface
                print('Direct import succeeded')
            except Exception:
                print('Direct import failed:')
                traceback.print_exc()
    except Exception:
        print('Adapter import failed:')
        traceback.print_exc()

if __name__ == '__main__':
    main()
