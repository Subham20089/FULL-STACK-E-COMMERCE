from flask import Flask, render_template, request, redirect, url_for, flash
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
import razorpay

app = Flask(__name__)
app.secret_key = 'your_secret_key'  

# Configure MongoDB
client = MongoClient('mongodb://localhost:27017/')
db = client['user_database']  
users_collection = db['users']  
contacts_collection = db['contacts']
subscriptions_collection = db['subscriptions']
shoe_subscriptions_collection = db['shoe_subscriptions']
shoe_users_collection = db['shoe_users']
user_subscription=db['subscription']

#mail verifaction 
from flask_mail import Mail, Message

# Configure Flask-Mail
app.config['MAIL_SERVER'] = 'smtp.gmail.com'  # For Gmail
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False
app.config['MAIL_USERNAME'] = 'trendxpress07@gmail.com'
app.config['MAIL_PASSWORD'] = 'kngy oody ssxm gdkd'
app.config['MAIL_DEFAULT_SENDER'] = 'trendxpress07@gmail.com'

mail = Mail(app)

# Razorpay keys
app.config['RAZORPAY_KEY_ID'] = 'your_key_id'
app.config['RAZORPAY_KEY_SECRET'] = 'your_key_secret'

# Initialize Razorpay client
razorpay_client = razorpay.Client(auth=(app.config['RAZORPAY_KEY_ID'], app.config['RAZORPAY_KEY_SECRET']))


@app.route('/')
def home():
    return render_template('index.html')

@app.route('/home')
def home_page():
    return render_template('home.html')

@app.route('/shoes')
def shoes_page():
    return render_template('shoes.html')

@app.route('/login')
def login_page():
    return render_template('login.html')
@app.route('/fashion')
def Fashion():
    return render_template('fashion.html') 
    
@app.route('/signup', methods=['POST'])
def signup():
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')

    # Check if user already exists
    existing_user = users_collection.find_one({'email': email})
    if existing_user:
        flash('User already exists. Please log in.', 'warning')
        return redirect(url_for('login_page'))

    hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
    users_collection.insert_one({'name': name, 'email': email, 'password': hashed_password})
    flash('Account created successfully!', 'success')
    return redirect(url_for('login_page'))

@app.route('/login', methods=['POST'])
def login():
    email = request.form.get('email')
    password = request.form.get('password')

    user = users_collection.find_one({'email': email})
    if user and check_password_hash(user['password'], password):
        flash('Login successful!', 'success')
        return redirect(url_for('home_page'))
    else:
        flash('Invalid credentials. Please try again.', 'danger')
        return redirect(url_for('login_page'))
@app.route('/contact', methods=['POST'])
def contact():
    name = request.form.get('name')
    email = request.form.get('email')
    message = request.form.get('message')

    
    contacts_collection.insert_one({'name': name, 'email': email, 'message': message})
    flash('Message sent successfully!', 'success')
    return redirect(url_for('home_page'))  

@app.route('/subscribe', methods=['POST'])
def subscribe():
    email = request.form.get('email')

    # Check if email already exists in the subscriptions collection
    existing_subscription = subscriptions_collection.find_one({'email': email})
    if existing_subscription:
        flash('You are already subscribed.', 'warning')
        return redirect(url_for('home_page'))

    subscriptions_collection.insert_one({'email': email})
    flash('Subscribed successfully!', 'success')
    return redirect(url_for('home_page'))

@app.route('/shoe_subscription', methods=['POST'])
def shoe_subscription():
    email = request.form.get('email')

    # Check if email already exists in the shoe_subscriptions collection
    existing_subscription = shoe_subscriptions_collection.find_one({'email': email})
    if existing_subscription:
        flash('You are already subscribed for shoe updates.', 'warning')
    else:
        shoe_subscriptions_collection.insert_one({'email': email})
        flash('Subscribed for shoe updates successfully!', 'success')

    # Redirect back to the shoes page
    return redirect(url_for('shoes_page'))

@app.route('/subscription', methods=['POST'])
def subscription():
    # Print request.form to debug the data received
    print("Received form data:", request.form)

    # Retrieve the email from the form
    email = request.form.get('email')

    if not email:
        flash('Please provide a valid email.', 'danger')
        return redirect(url_for('home_page'))

    # Check for existing subscription
    existing_subscription = user_subscription.find_one({'email': email})
    if existing_subscription:
        flash('You are already subscribed.', 'warning')
        return redirect(url_for('home_page'))

    # Insert the new subscription
    user_subscription.insert_one({'email': email})
    flash('Subscribed successfully!', 'success')

    # Send the subscription email
    send_subscription_email(email)
    
    return redirect(url_for('home_page'))

def send_subscription_email(email):
    """Function to send subscription email with an image attachment"""
    msg = Message(subject="Thank You for Subscribing!", recipients=[email])
    msg.body = "Thank you for subscribing to our website! Stay tuned for updates."
    msg.html = '''
        <h1>Thank You for Subscribing!</h1>
        <p>We're glad to have you with us. Keep an eye on your inbox for exciting updates!</p>
        <img src="cid:website_image" alt="Our Website" width="500">
    '''

    # Attach an image (make sure the path to the image is correct)
    try:
        with app.open_resource("static/image1/your_image.png") as img:
            # Ensure headers is a dictionary
            msg.attach("your_image.png", "image/png", img.read(), headers={'Content-ID': '<website_image>'})
    except FileNotFoundError:
        print("Image not found. Make sure the path is correct.")

    # Send the email
    try:
        mail.send(msg)
    except Exception as e:
        print(f"Error sending email: {e}")


if __name__ == '__main__':
    app.run(debug=True)
