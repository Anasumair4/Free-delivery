FROM httpd:2.4-alpine

COPY apache.conf /usr/local/apache2/conf/extra/apache.conf

RUN sed -i \
    -e 's/^#LoadModule proxy_module/LoadModule proxy_module/' \
    -e 's/^#LoadModule proxy_http_module/LoadModule proxy_http_module/' \
    -e 's/^#LoadModule proxy_wstunnel_module/LoadModule proxy_wstunnel_module/' \
    -e 's/^#LoadModule rewrite_module/LoadModule rewrite_module/' \
    /usr/local/apache2/conf/httpd.conf

RUN echo 'Include /usr/local/apache2/conf/extra/apache.conf' >> /usr/local/apache2/conf/httpd.conf
