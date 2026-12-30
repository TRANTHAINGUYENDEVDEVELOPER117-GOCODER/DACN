FROM nginx:1.29-alpine
RUN apk add --no-cache openssl && rm /etc/nginx/conf.d/default.conf
COPY nginx.conf.template /etc/nginx/templates/banksecure.conf.template
COPY --chmod=755 nginx-certs.sh /docker-entrypoint.d/05-certs.sh
