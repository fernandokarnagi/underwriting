import boto3
import json
import logging

logger = logging.getLogger()
logger.setLevel("INFO")

class WebSocketContext:
    """Singleton class to store and access websocket connection details"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(WebSocketContext, cls).__new__(cls)
            cls._instance.connection_id = None
            cls._instance.domain_name = None
            cls._instance.stage = None
        return cls._instance
    
    def set_connection(self, connection_id, domain_name, stage):
        """Set the websocket connection details"""
        self.connection_id = connection_id
        self.domain_name = domain_name
        self.stage = stage
    
    def send_json(self, data):
        """Send data to the websocket"""
        if not self.connection_id or not self.domain_name or not self.stage:
            error_msg = "WebSocket connection not initialized"
            logger.error(error_msg)
            return {"error": error_msg}
        
        try:
            apigw_management = boto3.client(
                'apigatewaymanagementapi',
                endpoint_url=f'https://{self.domain_name}/{self.stage}'
            )

            apigw_management.post_to_connection(
                ConnectionId=self.connection_id,
                Data=json.dumps(data)
            )
            return {"success": True, "message": "Data sent to websocket client"}
        except Exception as e:
            error_msg = f"Error sending data to websocket: {str(e)}"
            logger.error(error_msg)
            return {"error": error_msg}
