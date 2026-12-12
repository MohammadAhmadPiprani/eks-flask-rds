# Flask App on Amazon EKS with RDS (MariaDB)

A small Flask application containerized with Docker and deployed to **Amazon EKS**. It is exposed to the internet through a Kubernetes `LoadBalancer` service and reads data from an **Amazon RDS (MariaDB)** database.

This project demonstrates the full path from code to a running cloud application: build an image, push it to Docker Hub, deploy it on Kubernetes, and connect it to a managed database.

---

## Architecture

```
User (browser / curl)
        |
        v
AWS Load Balancer  (port 80)
        |
        v
Kubernetes Service  (port 80 -> targetPort 5000)
        |
        v
Flask Pods x3  (Deployment, container port 5000)
        |
        v
Amazon RDS (MariaDB)  (port 3306)
```

## Tech stack

- **Python 3.8** and **Flask**
- **mysql-connector-python** (works with MariaDB)
- **Docker** and **Docker Hub**
- **Kubernetes** on **Amazon EKS**
- **Amazon RDS** (MariaDB engine)

---

## Project structure

```
.
├── app.py              # Flask application
├── Dockerfile          # Container image definition
├── deployment.yaml     # Kubernetes Deployment (3 replicas)
├── service.yaml        # Kubernetes Service (type LoadBalancer)
└── README.md
```

## Application endpoints

| Route   | Description                                              |
|---------|----------------------------------------------------------|
| `/`     | Returns a welcome message. Does not touch the database.  |
| `/data` | Reads all rows from a database table and returns JSON.   |

---

## Prerequisites

- An AWS account with an **EKS cluster** and at least one worker node group
- `kubectl` configured for your cluster (`aws eks update-kubeconfig --name <cluster> --region <region>`)
- `docker` installed, and a Docker Hub account
- An **RDS MariaDB** instance with a database and at least one table
- Network access from the cluster to RDS (see [Database networking](#database-networking))

---

## Setup and deployment

### 1. Prepare the database

Connect to your RDS instance and make sure a table exists:

```bash
mysql -h <RDS_ENDPOINT> -u <DB_USER> -p <DB_NAME>
```

```sql
SHOW TABLES;
-- Example table for testing:
CREATE TABLE users (id INT PRIMARY KEY AUTO_INCREMENT, name VARCHAR(50));
INSERT INTO users (name) VALUES ('Ali'), ('Sara');
```

### 2. Configure the app

In `app.py`, replace `your-table` in this line with your real table name:

```python
cursor.execute('SELECT * FROM users')
```

Set your RDS endpoint, user, and database name in the connection settings.

> **Security note:** This demo keeps the setup simple and does not use Kubernetes Secrets. The database credentials in the code are placeholders in this repository, and the real password has been changed. Never commit real credentials to GitHub (see [Security notes](#security-notes)).

### 3. Build and push the image

```bash
docker build -t <dockerhub-username>/eks-vpc .
docker login
docker push <dockerhub-username>/eks-vpc
```

### 4. Deploy to Kubernetes

Make sure the `image:` field in `deployment.yaml` matches the image you pushed, then:

```bash
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
```

### 5. Verify

```bash
kubectl get pods
kubectl get svc
```

Wait until the service shows an `EXTERNAL-IP` (a load balancer DNS name). It can take 2 to 5 minutes for it to start responding.

```bash
curl http://<EXTERNAL-IP>/        # Welcome message
curl http://<EXTERNAL-IP>/data    # Database rows as JSON
```

Use `http://`, not `https://`, because the load balancer listens on port 80.

---

## Database networking

The pods connect to RDS on port **3306**, so the network path must be open:

- **Same VPC:** allow inbound `3306` on the RDS security group from the EKS node security group.
- **Different VPC or region:** use **VPC peering** (the VPC CIDR blocks must not overlap), add routes to each VPC's route tables, and allow `3306` in the RDS security group from the other VPC's CIDR.
- Avoid making the database publicly accessible unless this is a short-lived test.
