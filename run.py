from app import create_app

# The factory builds the app; this module just runs it

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)