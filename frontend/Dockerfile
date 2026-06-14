# Serve the static front end with nginx.
FROM nginx:alpine

# Replace the default site with our static files.
COPY . /usr/share/nginx/html

# A small custom config so that visiting "/" serves home.html.
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
