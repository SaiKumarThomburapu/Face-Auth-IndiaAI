import sys
print(f"Python version: {sys.version}\n")
print("Checking imports...\n")

imports = [
    ("numpy", "np"),
    ("cv2", "cv2"),
    ("onnx", "onnx"),
    ("onnxruntime", "onnxruntime"),
    ("insightface", "insightface"),
    ("faiss", "faiss"),
    ("fastapi", "fastapi"),
    ("gradio", "gradio"),
    ("loguru", "logger"),
]

success_count = 0
for module_name, import_as in imports:
    try:
        exec(f"import {module_name} as {import_as}")
        version = eval(f"{import_as}.__version__") if hasattr(eval(import_as), "__version__") else "installed"
        print(f"✅ {module_name:20s} {version}")
        success_count += 1
    except Exception as e:
        print(f"❌ {module_name:20s} ERROR: {e}")

print(f"\n{'='*50}")
print(f"✅ {success_count}/{len(imports)} packages loaded successfully!")
print(f"{'='*50}\n")

if success_count == len(imports):
    print("🎉 ALL DEPENDENCIES INSTALLED CORRECTLY!\n")
    print("Next step: Test InsightFace model loading...")
    
    try:
        from insightface.app import FaceAnalysis
        print("\n⏳ Loading InsightFace model (first time will download ~600MB)...")
        app = FaceAnalysis(name='buffalo_l', providers=['CPUExecutionProvider'])
        app.prepare(ctx_id=0, det_size=(640, 640))
        print("✅ InsightFace buffalo_l loaded successfully!")
        print(f"   Model details: {len(app.models)} sub-models loaded")
    except Exception as e:
        print(f"⚠️  InsightFace model loading issue: {e}")
        print("   This is normal on first run - models will download automatically")
else:
    print("⚠️  Some packages failed. Check errors above.")

