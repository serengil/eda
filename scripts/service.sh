cd ../src

# production server
gunicorn --workers=2 --timeout=3600 --bind=0.0.0.0:5000 "app:create_app()"