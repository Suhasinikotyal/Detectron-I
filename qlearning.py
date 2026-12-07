from flask import Flask, render_template, request, jsonify
import os
import cv2
import numpy as np
from tensorflow.keras.models import load_model, Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
import pickle
from werkzeug.utils import secure_filename
from tensorflow.keras.optimizers import Adam

# Initialize the Flask app
app = Flask(__name__)

# Set up image upload folder
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}

# Function to check allowed file extensions
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# Function to preprocess the image for CNN model
def preprocess_image(image_path):
    image = cv2.imread(image_path)  # Load the image
    image = cv2.resize(image, (224, 224))  # Resize to the required input size for the model
    image = np.expand_dims(image, axis=0)  # Add batch dimension
    image = image / 255.0  # Normalize the image
    return image

# Function to train a CNN model for image classification
def train_cnn_model():
    model = Sequential([
        Conv2D(32, (3, 3), activation='relu', input_shape=(224, 224, 3)),
        MaxPooling2D(pool_size=(2, 2)),
        Conv2D(64, (3, 3), activation='relu'),
        MaxPooling2D(pool_size=(2, 2)),
        Flatten(),
        Dense(128, activation='relu'),
        Dense(10, activation='softmax')  # Assuming 10 device categories
    ])
    model.compile(optimizer=Adam(), loss='categorical_crossentropy', metrics=['accuracy'])

    # Example: Load and preprocess your labeled image data
    # For the sake of the example, data should be prepared (X_train, y_train) accordingly
    # model.fit(X_train, y_train, epochs=10)

    # Save the trained model
    model.save("device_model.h5")
    return model

# Function to train an NLP model for text classification
def train_nlp_model():
    # Example text data and labels for training
    text_data = ["Device A", "Device B", "Device C", "Device D"]  # Add actual training queries
    labels = ["device_a", "device_b", "device_c", "device_d"]  # Corresponding device labels

    # Vectorize the text
    vectorizer = CountVectorizer()
    X_train = vectorizer.fit_transform(text_data)

    # Train a simple Naive Bayes model
    model = MultinomialNB()
    model.fit(X_train, labels)

    # Save the trained model and vectorizer
    pickle.dump(model, open("nlp_device_model.pkl", "wb"))
    pickle.dump(vectorizer, open("vectorizer.pkl", "wb"))
    return model, vectorizer

# Function to classify device based on text input (NLP)
def classify_device_from_text(query, model, vectorizer):
    query_vector = vectorizer.transform([query])  # Convert the query into feature vectors
    prediction = model.predict(query_vector)  # Predict the device category
    return prediction

# Route for the home page
@app.route('/')
def home():
    return render_template('index.html')

# Route for handling image upload
@app.route('/upload_image', methods=['POST'])
def upload_image():
    if 'image' not in request.files:
        return jsonify({"error": "No file part"})
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({"error": "No selected file"})
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Process the image and make a prediction
        cnn_model = load_model("device_model.h5")
        image = preprocess_image(filepath)
        prediction = cnn_model.predict(image)

        # For demonstration, assuming the output is a label (e.g., device name)
        predicted_label = np.argmax(prediction)  # Get the predicted label

        # Check if the model is confident enough, or return a 'not recognized' message
        if prediction[0][predicted_label] < 0.5:  # Confidence threshold (can be adjusted)
            predicted_label = "Device not recognized"

        return render_template('index.html', result=f"Predicted Device from Image: {predicted_label}")

    return jsonify({"error": "File type not allowed"})

# Route for handling text input
@app.route('/analyze_text', methods=['POST'])
def analyze_text():
    user_query = request.form['device_query']
    nlp_model, nlp_vectorizer = load_nlp_model()
    
    # Analyze the query using NLP
    prediction = classify_device_from_text(user_query, nlp_model, nlp_vectorizer)
    predicted_device = prediction[0]  # Assuming the model returns an array of predictions

    # Check if no device is predicted or recognized
    if predicted_device == "unknown":  # Adjust this condition based on your model's behavior
        predicted_device = "Device not recognized"

    return render_template('index.html', result=f"Predicted Device from Text: {predicted_device}")

# Route to train both models (for testing purposes)
@app.route('/train_models', methods=['GET'])
def train_models():
    # Train CNN model for image classification
    train_cnn_model()

    # Train NLP model for text classification
    train_nlp_model()

    return "Models trained successfully."

if __name__ == '__main__':
    app.run(debug=True)
