# Hangry Pets 

# Instructions:

Tools : Python 3 ( Version3.10 or newer) and git. These are the python libraries we use in this project : Flask, Werkzeug, pandas, and matplotlib and all these are listed in requirements.txt

# Step 1 :
Download the project from the Github and open the folder in VS code 
Can use this in terminal :
git clone https://github.com/bhattarainishan123/virtual_Pet.git
cd virtual_Pet

# Step 2:
Create and turn on the virtual environment which will keep the project libraries seperate from the what you already have in your computer:
python3 -m venv venv 
after that to activate use this if you are a macOS user : source venv/bin/activate and this : venv\Scripts\activate if you are windows user.

# Step 3:
Install all the required libraries 
pip install -r requirements.txt and this will install all the required tools for this project to run in your computer.
Note : requirements.txt is already in the folder

# Step 4:
Create the database. This is only needed once when we are doing a fresh installation: 
In terminal run python setup_db.py. This will creates database/pet.db with all four tables User, Species, Pets and Activity and 31 different species. If pet.db already exists, the script will stop with an error so the old data is not overwritten. To start over again you can simply delete database/pet.db and run the command again.

# Step 5:
run this command to start the website we use this debug mode so that it will be easier for us to fix the mistakes we did using the flask. 
flask --app app run --debug --port 5001. 
After running this command open a web browser and go to http://127.0.0.1:5001 . Click "Sign up" to create an account. after that adopt a pet give it a name and start using the Feed, Play, and Sleep buttons. Visit the History page to see the weekly chart. TO stop the website just press Ctrl + C in the terminal .
