import ssl
from django.core.mail.backends.smtp import EmailBackend as SMTPEmailBackend


class CustomEmailBackend(SMTPEmailBackend):
    """
    Custom email backend that handles SSL certificate issues
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Create SSL context that doesn't verify certificates
        self.ssl_context = ssl.create_default_context()
        self.ssl_context.check_hostname = False
        self.ssl_context.verify_mode = ssl.CERT_NONE
        # Disable SSL verification completely
        self.ssl_context.set_ciphers('DEFAULT@SECLEVEL=1')
    
    def open(self):
        """
        Override the open method to use our custom SSL context
        """
        if self.connection:
            return False

        connection_params = {
            'local_hostname': getattr(self, 'local_hostname', None),
        }
        
        if self.timeout is not None:
            connection_params['timeout'] = self.timeout
            
        try:
            self.connection = self.connection_class(
                self.host, self.port, **connection_params
            )
            
            # Handle TLS
            if self.use_tls:
                self.connection.ehlo()
                self.connection.starttls(context=self.ssl_context)
                self.connection.ehlo()
            elif self.use_ssl:
                # For SSL connections, wrap the socket
                self.connection = self.connection_class(
                    self.host, self.port, context=self.ssl_context, **connection_params
                )
                
            if self.username and self.password:
                self.connection.login(self.username, self.password)
                
            return True
            
        except Exception as e:
            if not self.fail_silently:
                raise e
            return False