#Get dependancies
from mcpi.minecraft import Minecraft
from mcpi import block
import time, pygame

#Import levels
from levels import Levels

time.sleep(10)

#Initalise Classes
levels = Levels()
mc = Minecraft.create()
pygame.mixer.init()

#Load sounds
levelWin = pygame.mixer.Sound('levelWin.wav')
press = pygame.mixer.Sound('press.wav')
startNoise = pygame.mixer.Sound('startNoise.wav')
win = pygame.mixer.Sound('win.wav')

#Important variables
xPos = 0
yPos = 0

xSize = 0
ySize = 0
zSize = 0

xStart = 0
yStart = 0
zStart = 0

map = []

thingsSaid = []

currentLevel = 1

#This function creates a level
def createLevel(level):
    global xPos, yPos
    global xSize, ySize, zSize
    global xStart, yStart, zStart
    global map

    zSize = 0
    map = [[j for j in i] for i in level]

    #Size of the room
    xSize = len(level[0])
    ySize = len(level)
    zSize = 11

    #Variables for indexing the map
    xStart = -xSize // 2 + 1
    yStart = -ySize // 2 + 65
    zStart = zSize//2+1

    #Create the general room that the game will take place in
    mc.setBlocks(-xSize // 2, -ySize // 2 + 64, -zSize // 2, xSize // 2 + 1, ySize // 2 + 1 + 64, zSize // 2 + 2, block.GLOWSTONE_BLOCK)
    mc.setBlocks(-xSize // 2 + 1, -ySize // 2 + 1 + 64, -zSize // 2 + 1, xSize // 2, ySize // 2 + 64, zSize // 2 + 1, block.AIR)

    #Create the controller
    mc.setBlock(1,-ySize // 2 + 65,0,block.WOOL.id,5) #Lime
    mc.setBlock(-1,-ySize // 2 + 65,0,block.WOOL.id,11) #Blue
    mc.setBlock(0,-ySize // 2 + 65,-1,block.WOOL.id,4) #Yellow
    mc.setBlock(0,-ySize // 2 + 65,1,block.WOOL.id,14) #Red
    mc.setBlock(0,-ySize // 2 + 65,0,block.TRAPDOOR)

    #Create the map
    for x in range(xSize):
        for y in range(ySize):

            mc.setBlock(xStart + x, yStart + y, zStart, levels.blockMap.get(level[-y-1][xSize-x-1]))
            
            #Set the player location
            if (level[-y-1][xSize-x-1] == -1):
                xPos = x
                yPos = y


    #Set the player position inside the room
    mc.player.setPos(0.5, -ySize // 2 + 66, 0.5)
    mc.player.setPitch(0)
    mc.player.setRotation(0)

#This function manages input
def input(level):
    global xPos, yPos
    global xStart, yStart, zStart
    global running, thingsSaid

    #Get what button is pressed
    time.sleep(0.1)
    events = mc.events.pollBlockHits()
    for e in events:                        #check every event from the list
        blockHit = mc.getBlockWithData(e.pos.x,e.pos.y,e.pos.z)

        #Reseting level
        if (blockHit.id == 96):
            mc.postToChat(f"Resetting level...")
            createLevel(levels.getLevel(level+1))
            levelWin.play()
        
        #Player Movement
        if blockHit.id == block.WOOL.id:

            press.play()

            xNew = 0
            yNew = 0
            
            #Move Up
            match blockHit.data:
                case 11: #Move Right
                    xNew = -1
                case 5: #Move Left
                    xNew = 1
                case 4: #Move Down
                    yNew = -1
                case 14: #Move Up
                    yNew = 1
            
            touching = mc.getBlock(xStart + xNew + xPos, yStart + yNew + yPos, zStart)
            
            #Move into new tile if touching nothing
            if (touching == 0):
                

                #Move to the new player position
                mc.setBlock(xStart + xPos, yStart + yPos, zStart, block.AIR)
                mc.setBlock(xStart + xPos + xNew, yStart + yPos + yNew, zStart, block.DIAMOND_BLOCK)

                #Set the new player location
                xPos += xNew
                yPos += yNew

            #Move around iron blocks
            elif (touching == 42):
                
                iterating = True
                i = 2
                while iterating:

                    futureTouching = mc.getBlock(xStart + xPos + xNew * i, yStart + yPos + yNew * i, zStart)

                    if (futureTouching == 0):
                        #Move to the new player position
                        mc.setBlock(xStart + xPos, yStart + yPos, zStart, block.AIR)
                        mc.setBlock(xStart + xPos + xNew, yStart + yPos + yNew, zStart, block.DIAMOND_BLOCK)
                        mc.setBlock(xStart + xPos + xNew * i, yStart + yPos + yNew * i, zStart, block.IRON_BLOCK)

                        #Set the new player location
                        xPos += xNew
                        yPos += yNew

                        #Stop searching
                        iterating = False

                    #If couldn't find a way, break the loop
                    elif ((xStart + xPos + xNew * i > xSize) or (xStart + xPos + xNew * i < 0) or (yStart + yPos + yNew * i > ySize) or (yStart + yPos + yNew * i < 0)) and not (futureTouching == 42):
                        iterating = False

                    i += 1

            #Win the game if touching gold
            elif (touching == 41):
                if not f"Level {level+1} won!" in thingsSaid:
                    levelWin.play()
                    thingsSaid.append(f"Level {level+1} won!")
                    mc.postToChat(f"Level {level+1} won!")
                running = False

#Create New Level
createLevel(levels.getLevel(1))

#Preamble before
startNoise.play()
mc.postToChat(f"Welcome, my unwitting guest, to The Cube of Eternity! A masterpiece of my own design. You see, you're not just in an escape room—you are the escape room. Trapped within this steel labyrinth, every wall, every corner, every flickering screen dances to my whims.")
time.sleep(3)
mc.postToChat(f"But don’t worry, I’ve made it simple: all you need to do is play my little video game. The rules? Win, and you might earn your freedom. Lose... well, let’s just say this cube will be the last thing you see.")
time.sleep(3)
mc.postToChat(f"*The villain's laugh echoes through the cube.*")
time.sleep(3)
mc.postToChat(f"========== How to Play ==========")
mc.postToChat(f"- Control the diamond block by left clicking the wool blocks.")
mc.postToChat(f"- Reset the level by left clicking the trapdoor.")
mc.postToChat(f"- Reach the gold block to win.")

levelWin.play()
pygame.mixer.music.load("music.mp3")
pygame.mixer.music.play(-1)

for level in range(levels.getNumLevels()):

    #Game loop for that level
    running = True
    while running:
        input(level)

    if not (level+1 == levels.getNumLevels()):
        createLevel(levels.getLevel(level+2))

win.play()
pygame.mixer.music.stop()
mc.postToChat("You win!")
mc.player.setPos(0, 0, 0)
time.sleep(3)