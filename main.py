import pygame
from math import floor
from math import ceil

pygame.init()

class Menu:
    def __init__(self, buttons):
        ''' Creates a menu. '''
        self.buttons = buttons
        self.isShowing = False

    def show(self):
        ''' Shows the menu. '''
        self.isShowing = True

    def hide(self):
        ''' Hides the menu. '''
        self.isShowing = False

    def displayButtons(self):
        ''' Displays the buttons associated with the menu. '''
        if self.isShowing == True:
            for button in self.buttons:
                button.draw()
                button.checkMouse()

class Button:
    def __init__(self, location, name, image):
        ''' Creates a button. '''
        self.location = location
        self.image = pygame.image.load(image)
        self.size = self.image.get_size()
        self.name = name
        self.cooldown = 0

    def mouseHovering(self):
        ''' Checks if the mouse is hovering over the button. '''
        pos = pygame.mouse.get_pos()
        mouseX = pos[0]
        mouseY = pos[1]
        x = self.location[0]
        y = self.location[1]
        width = self.size[0]
        height = self.size[1]

        if mouseX >= x:
            if mouseX <= x + width:
                if mouseY >= y:
                    if mouseY <= y + height:
                        return True
        return False

    def checkMouse(self):
        ''' Checks if the button is clicked. '''
        leftClick = pygame.mouse.get_pressed()[0]

        if self.mouseHovering():
            if leftClick:
                if self.cooldown == 0:
                    self.buttonPressed()

        if self.cooldown > 0:
            self.cooldown -= 1

    def buttonPressed(self):
        ''' Runs when the button is pressed. '''
        self.cooldown = 30
        if self.name == "play":
            global game # Means the global variable game is changed
            game = True # Allows the game logic to run in the main loop
            mainMenu.hide() # Hides the main menu
            settingsMenu.hide() # Hides the settings menu, if it wasn't already hidden

        elif self.name == "settings": # If the settings button is clicked
            settingsMenu.show() # Displays the settings menu

        elif self.name == "close settings":
            settingsMenu.hide() # Hides the settings menu

        elif self.name == "fullscreen":
            global fullscreen
            if fullscreen == False:
                fullscreen = True
                pygame.display.set_mode((screenWidth, screenHeight), pygame.FULLSCREEN) # Makes the window Fullscreen
            else:
                fullscreen = False
                pygame.display.set_mode((screenWidth, screenHeight)) # Makes the window back to windowed mode

    def draw(self):
        ''' Renders the button. '''
        window.blit(self.image, (self.location[0], self.location[1])) # Renders the image on to the window

class Level:
    def __init__(self, collectables, startingX, startingY, length, tiles):
        ''' Creates a level. '''
        self.collectables = collectables
        self.startingX = startingX
        self.startingY = startingY
        self.length = length
        self.tiles = tiles

    def getTileIndex(self, x, y):
        ''' Returns the index of a tile at given co-ordinates. '''
        index = floor(x / tileSize)
        index = index + (floor(y / tileSize) * self.length)
        return index

    def getTile(self, x, y):
        ''' Retuns the tile at a given location. '''
        index = self.getTileIndex(x, y)
        try:
            return self.tiles[index] # Loops back around if given co-ordinates is outside of level
        except:
            print("X: " + str(x) + " Y: " + str(y) + " Index: " + str(index))
            return 0

    def collect(self, index):
        self.tiles[index] = 0
        self.collectables -= 1

        if self.collectables == 0:
            mainMenu.show() # Shows the main menu
            global game
            game = False # Stops the game logic from running

    def draw(self):
        ''' Renders the level. '''
        count = 0
        for tile in self.tiles: # Loops through every tile in the tiles attribute
            if tile > 0:

                # Determines where tiles are rendered
                x = ((count % self.length) * tileSize) - cameraX
                y = (floor(count / self.length) * tileSize) - cameraY

                # Colour of tile depends on what the tile is
                if tile != 100:
                    colour = (200, 200, 200) # If the tile is a simple solid block, make it grey
                else:
                    colour = (200, 215, 0) # If the tile is a collectable, make it gold

                pygame.draw.rect(window, colour, (x, y, tileSize, tileSize)) # Renders the tile at the calculated location
            count += 1

class Entity:
    def __init__(self, x, y, hitboxX, hitboxY):
        ''' Creates an entity. '''
        self.x = x
        self.y = y
        self.hitboxX = hitboxX # Length of hitbox
        self.hitboxY = hitboxY # Height of hitbox

    def draw(self):
        ''' Renders the entity. '''
        pygame.draw.rect(window, (255, 255, 255), (self.x - cameraX, self.y - cameraY, self.hitboxX, self.hitboxY)) # Draws the entity at it's co-ordinates 

class Player(Entity):
    def __init__(self, x, y, hitboxX, hitboxY):
        ''' Creates a player. '''
        Entity.__init__(self, x, y, hitboxX, hitboxY) # Calls the contructor method from the Entity class
        self.xVel = 0
        self.yVel = 0

    def draw(self):
        ''' Renders the player. '''
        pygame.draw.rect(window, (255, 255, 255), (player.x - cameraX, player.y - cameraY,
        self.hitboxX, self.hitboxY))

    def onGround(self):
        ''' Checks if the player is on the ground. '''
        checkY = self.y + self.hitboxY # Is set to 1 pixel below the player's hitbox
        checkX = floor(self.x / tileSize) * tileSize # Set to the x-coordinate of the tile to the bottom left of the player

        rightSideX = floor((self.x + self.hitboxX - 1) / tileSize) * tileSize
        while checkX <= rightSideX: # Loops through every tile between checkX and rightSideX
            if currentLevel.getTile(checkX, checkY) != 0: # If there is a tile, then the player can jump
                return True
            checkX += tileSize
        return False

    def checkForTiles(self, checkTiles, newCoord, velocity, tileCoord, hitboxLength):
        ''' Loops through tiles, and checks if any of the tiles are in the way of the player. '''
        collectable = -1
        move = True
        for coords in checkTiles:
            currentTile = currentLevel.getTile(coords[0], coords[1])
            if currentTile == 1: # Checks if any tile that would get in the way is a tile that can be collided with
                # Move the player to be next to the tile
                if velocity > 0:
                    newCoord = tileCoord - hitboxLength
                else:
                    newCoord = tileCoord + 1

                velocity = 0 # Delete the player's velocity, as they have hit a wall
                move = False
                break
            elif currentTile == 100: # If a tile is a collectable
                collectable = coords

        if move: # If the player has collided with any solid tiles
            if collectable != -1: # If a collectable was found that the player has touched
                index = currentLevel.getTileIndex(collectable[0], collectable[1])
                currentLevel.collect(index) # Get the index of the collectable and run the collect method

        return (newCoord, velocity) # Returns what the co-ordinate of the player should be set to, and what the velocity of the player should be set to

    def collideX(self):
        ''' Checks for collisions on the x-axis. '''
        newX = self.x + self.xVel
        checkTiles = [] # To contain a list of all tiles to be checked in the collision

        if self.xVel > 0:
            # This sets the tileX value to the very left side of the tile that needs to be checked
            tileX = floor((newX + self.hitboxX - 1) / tileSize) * tileSize
        else:
            # This sets the tileX value to the very right side of the tile that needs to be checked
            tileX = (ceil(newX / tileSize) * tileSize) - 1

        topSideY = floor(self.y / tileSize) * tileSize 
        bottomSideY = floor((self.y + self.hitboxY - 1) / tileSize) * tileSize

        tileY = topSideY
        while tileY <= bottomSideY: # Loops through every tile between topSideY and bottomSideY
            checkTiles.append((tileX, tileY)) # Tile is then added to list to be checked
            tileY += tileSize

        newValues = self.checkForTiles(checkTiles, newX, self.xVel, tileX, self.hitboxX) # Returns the co-ordinate and velocity
        newVelocity = newValues[1]
        newX = newValues[0]

        self.xVel = newVelocity
        return newX

    def collideY(self):
        ''' Checks for collisions on the y-axis. '''
        newY = self.y + self.yVel
        checkTiles = [] # To contain a list of all tiles to be checked in the collision

        # 
        if self.yVel > 0:
            tileY = floor((newY + self.hitboxY - 1) / tileSize) * tileSize
        else:
            tileY = (ceil(newY / tileSize) * tileSize) - 1

        leftSideX = floor(self.x / tileSize) * tileSize
        rightSideX = floor((self.x + self.hitboxX - 1) / tileSize) * tileSize

        tileX = leftSideX
        while tileX <= rightSideX: # Loops through every tile between leftSideX and rightSideX
            checkTiles.append((tileX, tileY)) # Tile is then added to list to be checked
            tileX += tileSize

        newValues = self.checkForTiles(checkTiles, newY, self.yVel, tileY, self.hitboxY)
        newVelocity = newValues[1]
        newY = newValues[0]

        self.yVel = newVelocity
        return newY

    def move(self, x, y):
        ''' Moves the player by the given x and y values. '''
        self.xVel += x
        self.yVel += y

        self.xVel *= 0.8
        self.yVel += 1

        newX = self.x
        newY = self.y
        if self.xVel != 0:
            newX = self.collideX()

        if self.yVel != 0:
            newY = self.collideY()

        self.x = newX
        self.y = newY

    def reset(self):
        self.x = 0
        self.y = 0
        self.xVel = 0
        self.yVel = 0

# Global Functions

def movePlayer(keys):
    ''' Processes the given keys to move the player accordingly. Not to be confused with the move method in the Player class. '''
    xVel = 0
    yVel = 0

    # Moving left and right
    if keys[pygame.K_d]:
        xVel += 3
    if keys[pygame.K_a]:
        xVel -= 3

    # Jumping
    if keys[pygame.K_w]:
        if player.onGround():
            yVel = -20

    player.move(xVel, yVel)

    global cameraX, cameraY # Means that the global variables cameraX and cameraY can be adjusted in the function
    cameraX += ((player.x - (screenWidth / 2) + (player.hitboxX / 2)) - cameraX) / 4
    cameraY += ((player.y - (screenHeight / 2) + (player.hitboxY / 2)) - cameraY) / 4


# Global Variables

# First Level
level1 = Level(0, 0, 0, 16, [
0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 
0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 
0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 
0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 
0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 
0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 
0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 
0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 
1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1 
])

# A second, larger level
level2 = Level(3, 0, 5, 48, [
1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 100, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1,
1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1,
1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1,
1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1,
1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1,
1, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 100, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1,
1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1,
1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 100, 0, 1,
1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1,
1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1
])

# Menu
mainMenuButtons = [Button((100, 305), "play", "assets/buttons/play.png"),
Button((100, 400), "settings", "assets/buttons/settings.png")]
mainMenu = Menu(mainMenuButtons)
mainMenu.show()

settingsMenuButtons = [Button((700, 305), "fullscreen", "assets/buttons/fullscreen.png"),
Button((700, 360), "close settings", "assets/buttons/close.png")]
settingsMenu = Menu(settingsMenuButtons)

# The Level
currentLevel = level2
tileSize = 80
# Entities
player = Player(160, 540, 60, 60)
# The Window
fullscreen = False
cameraX = 0
cameraY = 0
screenWidth = 1280
screenHeight = 720
window = pygame.display.set_mode((screenWidth, screenHeight))
pygame.display.set_caption('Leap Quest')


# Main Loop
clock = pygame.time.Clock()
run = True
game = False

while run:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

    window.fill((100, 100, 100)) # Starts with an empty canvas to be drawn over

    if game:
        keys = pygame.key.get_pressed()

        movePlayer(keys) # Checks for keyboard input to then move the player.

        currentLevel.draw() # Renders the level and all of its tiles
        player.draw() # Renders the player

    else:
        mainMenu.displayButtons() # Displays the main menu.
        settingsMenu.displayButtons()

    pygame.display.update()
    # Limits game to 60 FPS.
    clock.tick(60)

pygame.quit()
# 13
