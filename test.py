from datetime import datetime
class Photo: 
    def __init__(self, path, user_id):
            self.path = path 
            self.user_id = user_id

class Step: 
    def __init__(self, number, header, contents, has_image, image):
        self.number = number 
        self.header = header 
        self.contents = contents
        self.has_image = has_image
        self.image = image 

class Comment:
    def __init__(self, post_id=None, user_id=None, content=None, date=None):
        self.post_id = post_id 
        self.user_id = user_id 
        self.content = content 
        self.date = str(datetime.date(datetime.now()))

    def addPostId(self, id=None):
        self.post_id = id 
        return self 

    def addUserId(self, id=None):
        self.user_id = id 
        return self 

    def addContent(self, content=None):
        self.content = content
        return self 

photos = ["tag1", "mustard", "goop"]

phts = ""

for index, pht in enumerate(photos): 
    pht: Step = pht 
    if index == 0: 
        phts = phts + '"' + pht + '"'  
    else: 
        phts = phts + ',"' + pht + '"'
         

photosos = '{' + str(phts) + '}'
print(photosos)