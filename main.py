from app import create_app

print("Creating Flask app...")  # 👈 Add this

weekly_attdn = create_app()

if __name__ == '__main__':
    print("Running Flask app...")  # 👈 Add this
    weekly_attdn.run(debug=True)

