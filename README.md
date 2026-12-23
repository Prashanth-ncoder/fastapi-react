# Developing a Single Page App with FastAPI and React

### Want to learn how to build this?

Check out the [tutorial](https://testdriven.io/blog/fastapi-react/).

## Want to use this project?

1. Fork/Clone

1. Run the server-side FastAPI app in one terminal window:

    ```sh
    $ cd backend
    $ python3.13 -m venv env
    $ source env/bin/activate
    (env)$ pip install -r requirements.txt
    (env)$ python main.py
    ```

    Navigate to [http://localhost:8000](http://localhost:8000)

1. Run the client-side React app in a different terminal window:

    ```sh
    $ cd frontend
    $ npm install
    $ npm run dev
    ```

    Navigate to [http://localhost:5173](http://localhost:5173)

## Run with Docker

Build and run the backend in a container (from the repository root):

```sh
$ docker build -t fastapi-react-backend ./backend
$ docker run -p 8000:8000 fastapi-react-backend
```

Navigate to [http://localhost:8000](http://localhost:8000)

The image installs `fastapi` and `uvicorn` directly (the repository has no `requirements.txt`), starts the server with `uvicorn` on `0.0.0.0:8000` and runs as a non-root user.
