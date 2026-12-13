import sys

libs = [
    'pandas', 'numpy', 'scipy', 'statsmodels', 
    'sklearn', 'xgboost', 'shap', 'matplotlib', 
    'seaborn', 'fastapi', 'uvicorn', 'pydantic', 
    'joblib', 'pytest'
]

print("Python executable:", sys.executable)
print("Python version:", sys.version)
print("\nLibrary status:")
for lib in libs:
    try:
        mod = __import__(lib)
        ver = getattr(mod, '__version__', 'unknown')
        print(f"  [OK] {lib:15s} (v{ver})")
    except ImportError as e:
        print(f"  [MISSING] {lib:15s} - {e}")
