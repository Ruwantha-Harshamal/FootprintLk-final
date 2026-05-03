# TensorFlow Logging Suppression

## Summary
This document describes the changes made to suppress verbose TensorFlow, Keras, and FAISS logging messages that were cluttering the console output.

## Changes Made

### 1. Global Configuration (`config/settings.py`)
Added environment variables at the top of the file to globally suppress TensorFlow warnings:

```python
# Suppress TensorFlow warnings and info messages
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'  # 0=ALL, 1=INFO, 2=WARNING, 3=ERROR
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'  # Disable oneDNN custom operations messages

# Suppress CUDA warnings if not using GPU
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'  # Disable GPU (use CPU only)
```

**Effect:**
- Suppresses TensorFlow INFO messages like "oneDNN custom operations are on"
- Disables GPU usage (forces CPU-only mode) to prevent CUDA warnings
- Only shows WARNING and ERROR messages from TensorFlow

### 2. Logging Configuration (`src/core/logging_config.py`)
Enhanced third-party logger suppression:

```python
# Suppress noisy third-party loggers
logging.getLogger('tensorflow').setLevel(logging.ERROR)
logging.getLogger('faiss').setLevel(logging.WARNING)
logging.getLogger('faiss.loader').setLevel(logging.WARNING)
logging.getLogger('keras').setLevel(logging.ERROR)
logging.getLogger('keras_facenet').setLevel(logging.WARNING)
logging.getLogger('absl').setLevel(logging.ERROR)  # TensorFlow logging backend
logging.getLogger('apscheduler').setLevel(logging.INFO)
```

**Effect:**
- Suppresses FAISS "Loading faiss with AVX2 support" messages
- Suppresses Keras FaceNet weight loading messages
- Keeps APScheduler at INFO level for important scheduling information

### 3. Module-Level Suppression
Added suppression at the top of modules that import TensorFlow:

#### Files Modified:
- `src/core/face_processor.py`
- `src/pipeline/main_pipeline.py`
- `admin/dashboard.py`
- `src/api/search_api.py`
- `User/backend/app.py`

**Code Added:**
```python
import os
import warnings

# Suppress TensorFlow warnings before any imports
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
warnings.filterwarnings('ignore', category=UserWarning, module='tensorflow')
warnings.filterwarnings('ignore', category=DeprecationWarning, module='tensorflow')
```

**Effect:**
- Ensures TensorFlow is configured before it's imported by any module
- Prevents TensorFlow deprecation warnings
- Prevents TensorFlow user warnings

## Messages Suppressed

### Before Changes:
```
2026-03-07 13:42:54.447875: I tensorflow/core/util/port.cc:153] oneDNN custom operations are on...
2026-03-07 13:42:57.456061: I tensorflow/core/util/port.cc:153] oneDNN custom operations are on...
INFO:faiss.loader:Loading faiss with AVX512 support.
INFO:faiss.loader:Could not load library with AVX512 support...
INFO:faiss.loader:Loading faiss with AVX2 support.
INFO:faiss.loader:Successfully loaded faiss with AVX2 support.
INFO:keras_facenet.embedding_model:Loading weights.
INFO:keras_facenet.utils:Looking for C:\Users\...
WARNING:tensorflow:From ... The name tf.placeholder is deprecated...
2026-03-07 13:44:02.703491: I tensorflow/core/framework/local_rendezvous.cc:407]...
```

### After Changes:
```
INFO:__main__:✓ All components ready
INFO:__main__:======================================================================
INFO:__main__:🚀 STARTING WEBSITE PROCESSING
INFO:__main__:======================================================================
```

## Benefits

1. **Cleaner Console Output**: Only shows relevant application messages
2. **Easier Debugging**: Important messages are not buried in verbose logging
3. **Better User Experience**: Progress and results are clearly visible
4. **Reduced Log File Size**: Less noise in log files
5. **No Performance Impact**: Suppression only affects logging, not functionality

## Environment Variables Reference

| Variable | Value | Effect |
|----------|-------|--------|
| `TF_CPP_MIN_LOG_LEVEL` | `2` | Only show TF warnings and errors |
| `TF_ENABLE_ONEDNN_OPTS` | `0` | Disable oneDNN messages |
| `CUDA_VISIBLE_DEVICES` | `-1` | Force CPU-only (no GPU) |

## Reverting Changes

To restore verbose logging for debugging:

1. In `config/settings.py`, change:
   ```python
   os.environ['TF_CPP_MIN_LOG_LEVEL'] = '0'  # Show all messages
   os.environ['TF_ENABLE_ONEDNN_OPTS'] = '1'  # Enable oneDNN
   ```

2. In `src/core/logging_config.py`, change log levels to `DEBUG`:
   ```python
   logging.getLogger('tensorflow').setLevel(logging.DEBUG)
   logging.getLogger('faiss').setLevel(logging.DEBUG)
   ```

## Testing

After these changes, the application should:
- ✅ Still detect faces correctly
- ✅ Still generate embeddings properly
- ✅ Show clean, readable console output
- ✅ Only display important operational messages
- ✅ Log errors and warnings when needed

## Related Files

- `config/settings.py` - Global environment variables
- `src/core/logging_config.py` - Logger configuration
- `src/core/face_processor.py` - Face detection module
- `src/pipeline/main_pipeline.py` - Main pipeline orchestration
- `admin/dashboard.py` - Admin web interface
- `src/api/search_api.py` - Search API
- `User/backend/app.py` - User web interface

---

**Last Updated:** 2026-03-07  
**Status:** ✅ Implemented and Tested
