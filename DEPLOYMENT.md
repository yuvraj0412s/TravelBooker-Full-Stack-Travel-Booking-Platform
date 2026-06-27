# Deployment Guide - Travel Booking System

## AWS Deployment Guide

### Prerequisites
- AWS Account with EC2 and RDS access
- Domain name (optional)
- SSL certificate (recommended)

### Step 1: Setup AWS RDS (MySQL)

1. **Create RDS Instance**
   ```bash
   # Login to AWS Console
   # Navigate to RDS service
   # Create MySQL 8.0 instance
   # Note down endpoint, username, and password
   ```

2. **Configure Security Groups**
   - Allow inbound traffic on port 3306 from EC2 security group
   - Configure VPC and subnets properly

### Step 2: Launch EC2 Instance

1. **Launch Ubuntu 20.04 LTS instance**
   ```bash
   # Choose t3.micro for testing or t3.small for production
   # Configure security groups for HTTP (80), HTTPS (443), and SSH (22)
   ```

2. **Connect to EC2 and setup environment**
   ```bash
   ssh -i your-key.pem ubuntu@your-ec2-ip
   
   # Update system
   sudo apt update && sudo apt upgrade -y
   
   # Install Python and dependencies
   sudo apt install python3-pip python3-venv nginx mysql-client git -y
   
   # Install additional packages
   sudo apt install python3-dev default-libmysqlclient-dev build-essential -y
   ```

### Step 3: Deploy Application

1. **Clone repository and setup**
   ```bash
   cd /home/ubuntu
   git clone <your-repo-url> travel_booking
   cd travel_booking
   
   # Create virtual environment
   python3 -m venv venv
   source venv/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   pip install gunicorn
   ```

2. **Configure settings for production**
   ```bash
   # Create environment file
   nano .env
   ```
   
   Add the following to .env:
   ```
   SECRET_KEY=your-super-secret-key-here
   DEBUG=False
   DATABASE_NAME=travel_booking_db
   DATABASE_USER=your-rds-username
   DATABASE_PASSWORD=your-rds-password
   DATABASE_HOST=your-rds-endpoint
   DATABASE_PORT=3306
   ALLOWED_HOSTS=your-domain.com,your-ec2-ip
   ```

3. **Update settings.py for production**
   ```python
   import os
   from decouple import config
   
   SECRET_KEY = config('SECRET_KEY')
   DEBUG = config('DEBUG', default=False, cast=bool)
   
   ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost').split(',')
   
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.mysql',
           'NAME': config('DATABASE_NAME'),
           'USER': config('DATABASE_USER'),
           'PASSWORD': config('DATABASE_PASSWORD'),
           'HOST': config('DATABASE_HOST'),
           'PORT': config('DATABASE_PORT'),
       }
   }
   
   # Static files
   STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
   ```

4. **Setup database and static files**
   ```bash
   # Run migrations
   python manage.py makemigrations
   python manage.py migrate
   
   # Collect static files
   python manage.py collectstatic --noinput
   
   # Create superuser
   python manage.py createsuperuser
   ```

### Step 4: Configure Gunicorn

1. **Create gunicorn socket**
   ```bash
   sudo nano /etc/systemd/system/gunicorn_travel.socket
   ```
   
   Add:
   ```
   [Unit]
   Description=gunicorn socket for travel booking
   
   [Socket]
   ListenStream=/run/gunicorn_travel.sock
   
   [Install]
   WantedBy=sockets.target
   ```

2. **Create gunicorn service**
   ```bash
   sudo nano /etc/systemd/system/gunicorn_travel.service
   ```
   
   Add:
   ```
   [Unit]
   Description=gunicorn daemon for travel booking
   Requires=gunicorn_travel.socket
   After=network.target
   
   [Service]
   User=ubuntu
   Group=www-data
   WorkingDirectory=/home/ubuntu/travel_booking
   ExecStart=/home/ubuntu/travel_booking/venv/bin/gunicorn \
             --access-logfile - \
             --workers 3 \
             --bind unix:/run/gunicorn_travel.sock \
             travel_booking.wsgi:application
   
   [Install]
   WantedBy=multi-user.target
   ```

3. **Start and enable services**
   ```bash
   sudo systemctl start gunicorn_travel.socket
   sudo systemctl enable gunicorn_travel.socket
   sudo systemctl start gunicorn_travel.service
   sudo systemctl enable gunicorn_travel.service
   ```

### Step 5: Configure Nginx

1. **Create Nginx configuration**
   ```bash
   sudo nano /etc/nginx/sites-available/travel_booking
   ```
   
   Add:
   ```nginx
   server {
       listen 80;
       server_name your-domain.com your-ec2-ip;
       
       location = /favicon.ico { access_log off; log_not_found off; }
       
       location /static/ {
           root /home/ubuntu/travel_booking;
       }
       
       location /media/ {
           root /home/ubuntu/travel_booking;
       }
       
       location / {
           include proxy_params;
           proxy_pass http://unix:/run/gunicorn_travel.sock;
       }
   }
   ```

2. **Enable site and restart Nginx**
   ```bash
   sudo ln -s /etc/nginx/sites-available/travel_booking /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

### Step 6: SSL Setup (Optional but Recommended)

1. **Install Certbot**
   ```bash
   sudo apt install certbot python3-certbot-nginx -y
   ```

2. **Obtain SSL certificate**
   ```bash
   sudo certbot --nginx -d your-domain.com
   ```

## PythonAnywhere Deployment

### Step 1: Upload Files
1. Upload your project files via Files tab
2. Open a Bash console

### Step 2: Setup Virtual Environment
```bash
mkvirtualenv --python=/usr/bin/python3.8 travel_booking_env
pip install -r requirements.txt
```

### Step 3: Configure Database
1. Create MySQL database in Databases tab
2. Update settings with PythonAnywhere database details

### Step 4: Setup Web App
1. Go to Web tab
2. Create new web app
3. Choose manual configuration with Python 3.8
4. Configure WSGI file
5. Set static files mapping

### Step 5: Final Steps
```bash
python manage.py migrate
python manage.py collectstatic
```

## Production Checklist

### Security
- [ ] DEBUG = False
- [ ] Strong SECRET_KEY
- [ ] ALLOWED_HOSTS configured
- [ ] HTTPS enabled
- [ ] Database credentials secured
- [ ] Regular security updates

### Performance
- [ ] Static files served efficiently
- [ ] Database indexed properly
- [ ] Caching configured
- [ ] CDN setup (optional)
- [ ] Monitoring enabled

### Backup
- [ ] Database backup strategy
- [ ] Code versioning
- [ ] Regular backups scheduled

### Monitoring
- [ ] Error logging configured
- [ ] Performance monitoring
- [ ] Uptime monitoring
- [ ] Log rotation setup

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Check RDS security groups
   - Verify database credentials
   - Test connection from EC2

2. **Static Files Not Loading**
   - Run collectstatic command
   - Check Nginx configuration
   - Verify file permissions

3. **Gunicorn Not Starting**
   - Check service logs: `sudo journalctl -u gunicorn_travel.service`
   - Verify socket permissions
   - Check Python path in service file

4. **Nginx Configuration Error**
   - Test configuration: `sudo nginx -t`
   - Check error logs: `sudo tail -f /var/log/nginx/error.log`
   - Verify upstream configuration

### Useful Commands

```bash
# Check service status
sudo systemctl status gunicorn_travel.service
sudo systemctl status nginx

# Restart services
sudo systemctl restart gunicorn_travel.service
sudo systemctl restart nginx

# View logs
sudo journalctl -u gunicorn_travel.service
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# Django management
python manage.py shell
python manage.py dbshell
python manage.py migrate
python manage.py collectstatic
```
