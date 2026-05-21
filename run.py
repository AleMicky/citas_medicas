from app import create_app

app = create_app()

if __name__ == "__main__":
    # Puerto 5001: en macOS el 5000 lo usa AirPlay (403 Forbidden / permiso denegado)
    app.run(debug=True, port=5001)