TO INITIALIZE

(in API/ directory)

Enter venv:
source venv/bin/activate

Create DB:
python3 db_setup

TO RUN

Run api_studio to add apis and endpoints

python3 server.py

TO SEND REQUESTS

(From another terminal window)

(GET)
curl localhost:3000/path-to-api/path-to-GET-endpoint

(POST)
curl -X POST localhost:3000/path-to-api/path-to-POST-endpoint