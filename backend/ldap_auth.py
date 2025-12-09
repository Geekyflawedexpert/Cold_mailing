import ldap
from typing import Optional
from config import LDAP_SERVER, LDAP_BASE_DN, LDAP_SEARCH_FILTER


class LDAPAuthService:
    def __init__(self):
        self.ldap_server = LDAP_SERVER
        self.base_dn = LDAP_BASE_DN
        self.search_filter = LDAP_SEARCH_FILTER
    
    def authenticate(self, username: str, password: str) -> dict:
        """
        Authenticate user against IITB LDAP server
        
        Args:
            username: IITB username (without @iitb.ac.in)
            password: User's password
            
        Returns:
            dict with success status and user info
        """
        try:
            # Initialize LDAP connection
            ldap_conn = ldap.initialize(self.ldap_server)
            ldap_conn.protocol_version = ldap.VERSION3
            ldap_conn.set_option(ldap.OPT_REFERRALS, 0)
            
            # Construct user DN (Distinguished Name)
            # Format depends on IITB's LDAP structure - adjust as needed
            user_dn = f"uid={username},{self.base_dn}"
            
            # Attempt to bind (authenticate)
            ldap_conn.simple_bind_s(user_dn, password)
            
            # If bind succeeds, get user information
            search_filter = self.search_filter.format(username=username)
            result = ldap_conn.search_s(
                self.base_dn,
                ldap.SCOPE_SUBTREE,
                search_filter,
                ['uid', 'cn', 'mail', 'displayName']
            )
            
            if result:
                dn, attrs = result[0]
                user_info = {
                    "success": True,
                    "username": username,
                    "email": attrs.get('mail', [b''])[0].decode('utf-8') if 'mail' in attrs else f"{username}@iitb.ac.in",
                    "full_name": attrs.get('cn', [b''])[0].decode('utf-8') if 'cn' in attrs else username,
                    "display_name": attrs.get('displayName', [b''])[0].decode('utf-8') if 'displayName' in attrs else username
                }
            else:
                user_info = {
                    "success": True,
                    "username": username,
                    "email": f"{username}@iitb.ac.in",
                    "full_name": username
                }
            
            ldap_conn.unbind_s()
            return user_info
            
        except ldap.INVALID_CREDENTIALS:
            return {
                "success": False,
                "error": "Invalid credentials",
                "message": "Incorrect username or password"
            }
        except ldap.SERVER_DOWN:
            return {
                "success": False,
                "error": "LDAP server unavailable",
                "message": "Cannot connect to IITB authentication server"
            }
        except Exception as e:
            return {
                "success": False,
                "error": "Authentication failed",
                "message": str(e)
            }
    
    def verify_user_exists(self, username: str) -> bool:
        """Check if a user exists in LDAP"""
        try:
            ldap_conn = ldap.initialize(self.ldap_server)
            ldap_conn.protocol_version = ldap.VERSION3
            
            # Anonymous bind for search (if allowed)
            ldap_conn.simple_bind_s()
            
            search_filter = self.search_filter.format(username=username)
            result = ldap_conn.search_s(
                self.base_dn,
                ldap.SCOPE_SUBTREE,
                search_filter
            )
            
            ldap_conn.unbind_s()
            return len(result) > 0
            
        except Exception:
            return False


# Global instance
ldap_auth_service = None


def get_ldap_auth_service():
    """Get or create LDAP auth service instance"""
    global ldap_auth_service
    if ldap_auth_service is None:
        ldap_auth_service = LDAPAuthService()
    return ldap_auth_service
