FROM python:3.12.3-slim

# Set the working directory in the container
WORKDIR /app



# Copy the requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the entire application code into the container
COPY . .

VOLUME /db

# Expose the port the app runs on
EXPOSE 5000

# Command to run the application using Uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "5000"]
