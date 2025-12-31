import re
import random
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from rest_framework.exceptions import ValidationError
import logging

logger = logging.getLogger(__name__)

# Chaocrypt cipher configuration
normal_case_map = [
    "a:101", "b:102", "c:103", "d:104", "e:105", "f:106", "g:107", "h:108",
    "i:109", "j:1010", "k:1011", "l:1012", "m:1013", "n:1014", "o:1015",
    "p:1016", "q:1017", "r:1018", "s:1019", "t:1020", "u:1021", "v:1022",
    "w:1023", "x:1024", "y:1025", "z:1026", "1:1027", "2:1028", "3:1029",
    "4:1030", "5:1031", "6:1032", "7:1033", "8:1034", "9:1035", "0:1036",
    "*:1037", "!:1038", "`:1039", "~:1040", "#:1041", "$:1042", "%:1043",
    "^:1044", "&:1045", "(:1046", "#:1047", "):1048", "-:1049", "_:1050",
    "=:1051", "+:1052", "|:1053", "\\:1054", "':1055", '\":1056', ";:1057",
    "::1058", "/:1059", "<:1060", ">:1061", "<:1062", ",:1063", ".:1064",
    "?:1065", "{:1066", "[:1067", "]:1068", "}:1069"
]

# Note: There are duplicate keys in the map (# appears twice with different values)
# This needs to be fixed. I'll create a cleaned version by taking first occurrence
cleaned_map = []
seen_keys = set()
for item in normal_case_map:
    key = item.split(':')[0]
    if key not in seen_keys:
        cleaned_map.append(item)
        seen_keys.add(key)

normal_case_map = cleaned_map
letts = ["a", "b", "c", "d"]
map_len = len(normal_case_map)


class HealthView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"status": "ok"})


class EncryptView(APIView):
    permission_classes = [AllowAny]
    
    def _encrypt_text(self, text, enc_level):
        """Internal encryption method"""
        text_len = len(text)
        
        if text_len < 1:
            return None
        
        encrypted_bin_list = []
        text = text.strip()
        
        for x in text:
            # Determine encryption level
            if enc_level == "n":
                level = random.randint(50, 100)
            elif enc_level == "m":
                level = random.randint(500, 1000)
            else:  # "a" for advanced
                level = random.randint(5000, 10000)
            
            # Convert to lowercase for letters, keep as is for others
            try:
                xj = x.lower()
            except:
                xj = x
            
            # Find matching character in map
            for j in normal_case_map:
                a = j.split(":")
                t = a[0]
                
                if t == xj:
                    e = int(a[-1])
                    ll = text_len + level
                    tsml = int(map_len + ll)
                    ne = int(e + tsml)
                    ne = f"{ne}{random.choice(letts)}{level}%{text_len}{random.choice(letts)}"
                    encrypted_bin_list.append(str(ne))
                    break
        
        return "".join(encrypted_bin_list)
    
    def post(self, request):
        """Encrypt a given text"""
        try:
            text = request.data.get('text', '')
            level = request.data.get('level', 'n')  # Default to normal
            
            if not text or not isinstance(text, str):
                return Response(
                    {"error": "Text is required and must be a string"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Map level input
            if level == "1" or level == "basic":
                enc_level = "n"
            elif level == "2" or level == "medium":
                enc_level = "m"
            elif level == "3" or level == "advanced":
                enc_level = "a"
            else:
                enc_level = "n"  # Default
            
            encrypted_text = self._encrypt_text(text, enc_level)
            
            if not encrypted_text:
                return Response(
                    {"error": "Encryption failed. Please check your input."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            return Response({
                "success": True,
                "original_text": text,
                "encrypted_text": encrypted_text,
                "level": enc_level,
                "message": "Text encrypted successfully"
            })
        
        except Exception as e:
            logger.error(f"Encryption error: {str(e)}")
            return Response(
                {"error": "Internal server error during encryption"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class DecryptView(APIView):
    permission_classes = [AllowAny]
    
    def _decrypt_text(self, encrypted_text):
        """Internal decryption method"""
        try:
            # Match pattern: digits + letter + digits + letter
            chunks = re.findall(r"\d+[a-zA-Z]\d+[a-zA-Z]", encrypted_text)
            
            if not chunks:
                return None
            
            decrypted_text = ""
            
            for chunk in chunks:
                chunk_parts = re.split(r"([a-zA-Z])", chunk)
                
                if len(chunk_parts) < 4:
                    continue
                
                number1 = int(chunk_parts[0])
                letter1 = chunk_parts[1]
                number2_str = chunk_parts[2]
                letter2 = chunk_parts[3]
                
                # Split number2 to get level and text length
                n2_split = number2_str.split("%")
                
                if len(n2_split) < 2:
                    continue
                
                try:
                    level = int(n2_split[0])
                    t_len = int(n2_split[1])
                except ValueError:
                    continue
                
                # Recreate the salt
                ll = t_len + level
                tsml = map_len + ll
                res_num = number1 - tsml
                
                # Find the original character in the map
                found = False
                for j in normal_case_map:
                    a = j.split(":")
                    t = a[0]
                    e = int(a[-1])
                    
                    if res_num == e:
                        decrypted_text += t
                        found = True
                        break
                
                if not found:
                    # If character not found, add a placeholder
                    decrypted_text += "?"
            
            return decrypted_text
        
        except Exception as e:
            logger.error(f"Decryption error: {str(e)}")
            return None
    
    def post(self, request):
        """Decrypt a given encrypted text"""
        try:
            encrypted_text = request.data.get('encrypted_text', '')
            
            if not encrypted_text or not isinstance(encrypted_text, str):
                return Response(
                    {"error": "Encrypted text is required and must be a string"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            decrypted_text = self._decrypt_text(encrypted_text)
            
            if decrypted_text is None:
                return Response(
                    {"error": "Decryption failed. Invalid encrypted text format."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            return Response({
                "success": True,
                "encrypted_text": encrypted_text,
                "decrypted_text": decrypted_text,
                "message": "Text decrypted successfully"
            })
        
        except Exception as e:
            logger.error(f"Decryption view error: {str(e)}")
            return Response(
                {"error": "Internal server error during decryption"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class BatchEncryptView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        """Encrypt multiple texts at once"""
        try:
            texts = request.data.get('texts', [])
            level = request.data.get('level', 'n')
            
            if not isinstance(texts, list) or len(texts) == 0:
                return Response(
                    {"error": "Texts must be a non-empty list"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Map level input
            if level == "1" or level == "basic":
                enc_level = "n"
            elif level == "2" or level == "medium":
                enc_level = "m"
            elif level == "3" or level == "advanced":
                enc_level = "a"
            else:
                enc_level = "n"
            
            results = []
            encrypt_view = EncryptView()
            
            for text in texts:
                if not isinstance(text, str):
                    results.append({
                        "original_text": str(text),
                        "encrypted_text": None,
                        "error": "Not a string"
                    })
                else:
                    encrypted = encrypt_view._encrypt_text(text, enc_level)
                    if encrypted:
                        results.append({
                            "original_text": text,
                            "encrypted_text": encrypted,
                            "error": None
                        })
                    else:
                        results.append({
                            "original_text": text,
                            "encrypted_text": None,
                            "error": "Encryption failed"
                        })
            
            return Response({
                "success": True,
                "level": enc_level,
                "results": results,
                "total": len(results)
            })
        
        except Exception as e:
            logger.error(f"Batch encryption error: {str(e)}")
            return Response(
                {"error": "Internal server error during batch encryption"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class CipherInfoView(APIView):
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Get information about the cipher"""
        return Response({
            "cipher_name": "Chaocrypt v3",
            "character_set_size": map_len,
            "supported_characters": [item.split(':')[0] for item in normal_case_map],
            "encryption_levels": {
                "n": "Normal (50-100)",
                "m": "Medium (500-1000)", 
                "a": "Advanced (5000-10000)"
            },
            "format": "Each character becomes: number + random_letter + level%original_length + random_letter"
        })