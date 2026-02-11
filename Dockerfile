# -----------------------------------------------------------
# Cream de la Crème — Frontend / API (Python + Flask)
# Designed for Red Hat OpenShift (runs as non-root, port 8080)
# -----------------------------------------------------------
FROM registry.access.redhat.com/ubi9/python-311:latest

# Labels for OpenShift
LABEL name="cream-de-la-creme" \
      version="1.0.0" \
      description="Ice Cream Fleet & Shop Management Application" \
      io.k8s.display-name="Cream de la Crème" \
      io.openshift.tags="python,flask,ice-cream"

# Set working directory
WORKDIR /opt/app-root/src

# Copy requirements first for layer caching
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ .

# Expose port 8080 (OpenShift default non-privileged port)
EXPOSE 8080

# Run with Gunicorn for production
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "4", "--timeout", "120", "wsgi:app"]
