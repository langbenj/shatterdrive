cd /home/claude/race; n=$#; timeout 300 python3 s1.py "$(python3 at.py "$@")" 720x405 | cut -c1-900
python3 -c "
from PIL import Image
n=$n;o=Image.new('RGB',(1440,405*((n+1)//2)))
for i in range(n):o.paste(Image.open('/tmp/v%d.png'%i).convert('RGB'),(i%2*720,i//2*405))
o.save('/tmp/sheet.png')"
