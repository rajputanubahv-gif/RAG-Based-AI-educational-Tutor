from backend.loaders.pdf_loader import PDFLoader

print('has_load', hasattr(PDFLoader(), 'load'))
print('callable', callable(getattr(PDFLoader(),'load', None)))
print('methods', [m for m in dir(PDFLoader) if not m.startswith('_')])
