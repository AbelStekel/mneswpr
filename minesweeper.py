import pygame
import random
import datetime

#define colors
black = (0, 0, 0)
white = (255, 255, 255)
grey = (127, 127, 127)
red = (255, 0, 0)
green = (0, 255, 0)
blue = (0, 0, 255)
pink = (255, 192, 203)

#for drawing the field
blockheight = 50
blockwidth = blockheight
padding = 3

gridsize = 9
menuheight = 3 * blockheight

#some quick math:
window_x = (gridsize * blockwidth) + padding
window_y = (gridsize * blockheight) + menuheight + padding

#creation basics
pygame.init()
pygame.display.set_icon(pygame.image.load('mine.png'))
pygame.display.set_caption('Classic Minesweeper')
game_window = pygame.display.set_mode((window_x, window_y))
font = pygame.font.SysFont('Bahnschrift', 24)
clock = pygame.time.Clock()

zeroimg = pygame.image.load('0.png')
oneimg = pygame.image.load('1.png')
twoimg = pygame.image.load('2.png')
threeimg = pygame.image.load('3.png')
fourimg = pygame.image.load('4.png')
fiveimg = pygame.image.load('5.png')
siximg = pygame.image.load('6.png')
sevenimg = pygame.image.load('7.png')
eightimg = pygame.image.load('8.png')
flagimg = pygame.image.load('flag.png')
happyimg = pygame.image.load('happy.png')
deathimg = pygame.image.load('death.png')
glassesimg = pygame.image.load('glasses.png')
wrongflagimg = pygame.image.load('wrongflag.png')

#start a game
#things to do: 
#- Spawn Mines
#- Draw grid / blocks + menu on top
#- Menu has timer and reset button
def game(highscore):
    #create list of mines
    mine_list = []
    #player can set flags
    flag_list = []
    #track clicked-on coordinates
    clicked_list = []

    starttime = datetime.datetime.now()

    #main loop
    while(1):

        game_window.fill(black)
        menusquare = pygame.Rect(padding, (2 * padding), window_x - (2 * padding), menuheight - padding)
        pygame.draw.rect(game_window, grey, menusquare)
        fixpaddingmenu = pygame.Rect(padding, menuheight - padding, window_x, padding)
        pygame.draw.rect(game_window, black, fixpaddingmenu)

        game_window.blit(happyimg, ((window_y / 3) + 10, 60))

        stop = False

        temp = datetime.datetime.now() - starttime
        secondspassed = temp.seconds

        x = 0
        while x <= 80:
            blockcoords = transform_int_to_coord(x)
            pygame.draw.rect(game_window, black, pygame.Rect(blockcoords[0], blockcoords[1], blockwidth, blockheight))
            pygame.draw.rect(game_window, white, pygame.Rect(blockcoords[0] + padding, blockcoords[1] + padding, blockwidth - 2 * padding, blockheight - 2 * padding))
            x += 1

        #handle mouse clicking
        for event in pygame.event.get():
            #close game
            if event.type == pygame.QUIT:  
                pygame.quit()
                quit()
                #mouse1 pressed
            elif event.type == pygame.MOUSEBUTTONDOWN:
                #track position[x][y]
                position = pygame.mouse.get_pos()

                #transform coordinate into grid entry and make normalised version
                position_fixed = normalise_coordinate(position)
                pos_on_grid = transform_coordinate_to_int(position_fixed)

                #left mouse button
                if event.button == 1:
                    #dont allow clicking in menu
                    if position[1] > menuheight:
                        #handle first click
                        if len(clicked_list) == 0:
                            while len(mine_list) < 10:
                                mine_list.append(gen_amine(mine_list, pos_on_grid))
                            if position_fixed not in clicked_list:
                                clicked_list.append(position_fixed)
                        else:
                            #if flags exist
                            if len(flag_list) > 0:
                                #check for flag on spot
                                i = 0
                                for flag in flag_list:
                                    #check if coords match
                                    if transform_int_to_coord(flag)[0] == position_fixed[0] and transform_int_to_coord(flag)[1] == position_fixed[1]:
                                        stop = True
                                    i += 1
                                #if looped thru entire list without finding a match, append list
                                if i >= len(flag_list) and stop == False:
                                    if position_fixed not in clicked_list:
                                        clicked_list.append(position_fixed)
                                    #putting this here means u won't be able to click on a flag after placing it
                                    #check for mine on spot
                                    for mine in mine_list:
                                    #check if grid entry matches mine
                                        if mine == pos_on_grid:
                                            game_over(mine_list, flag_list, clicked_list, secondspassed, highscore)
                            #if there are no flags yet, death is still an option
                            else:
                                    #check for mine on spot
                                    for mine in mine_list:
                                    #check if grid entry matches mine
                                        if mine == pos_on_grid:
                                            game_over(mine_list, flag_list, clicked_list, secondspassed, highscore)

                            j = 0
                            #check all clicked spots
                            for clicked in clicked_list:
                                position_fixed = normalise_coordinate(position)
                                #don't do anything if a matching coord was found
                                if position_fixed[0] == clicked[0] and position_fixed[1] == clicked[1]:
                                    stop = True
                                j += 1
                            #if checked entire list, append
                            if j >= len(clicked_list) and stop == False:
                                if position_fixed not in clicked_list:
                                    clicked_list.append(position_fixed)

                        if find_adjecent(position_fixed, mine_list) == 0:
                                if position_fixed not in clicked_list:
                                    clicked_list.append(position_fixed)
                                #check above
                                if position_fixed[1] >= menuheight + blockheight:
                                    checkabove = position_fixed[1] - blockheight
                                    if position_fixed[0] >= blockwidth:
                                        checkleft = position_fixed[0] - blockwidth
                                        #top left
                                        if [checkleft, checkabove] not in clicked_list:
                                            clicked_list.append([checkleft, checkabove])
                                    if position_fixed[0] < window_x - blockwidth - padding:
                                        checkright = position_fixed[0] + blockwidth
                                        #top right
                                        if [checkright, checkabove] not in clicked_list:
                                            clicked_list.append([checkright, checkabove])
                                    #top mid
                                    if [position_fixed[0], checkabove] not in clicked_list:
                                        clicked_list.append([position_fixed[0], checkabove])
                                #check below
                                if position_fixed[1] < window_y - blockheight - padding:
                                    checkbelow = position_fixed[1] + blockheight
                                    if position_fixed[0] >= blockwidth:
                                        checkleft = position_fixed[0] - blockwidth
                                        #bottom left
                                        if [checkleft, checkbelow] not in clicked_list:
                                            clicked_list.append([checkleft, checkbelow])
                                    if position_fixed[0] < window_x - blockwidth - padding:
                                        checkright = position_fixed[0] + blockwidth
                                        #bottom right
                                        if [checkright, checkbelow] not in clicked_list:
                                            clicked_list.append([checkright, checkbelow])
                                    #bottom mid
                                    if [position_fixed[0], checkbelow] not in clicked_list:
                                        clicked_list.append([position_fixed[0], checkbelow])
                                #check own row
                                if position_fixed[0] >= blockwidth:
                                    checkleft = position_fixed[0] - blockwidth
                                    if [checkleft, position_fixed[1]] not in clicked_list:
                                        clicked_list.append([checkleft, position_fixed[1]])
                                if position_fixed[0] < window_x - blockwidth - padding:
                                    checkright = position_fixed[0] + blockwidth
                                    if [checkright, position_fixed[1]] not in clicked_list:
                                        clicked_list.append([checkright, position_fixed[1]])
                    #reset button
                    elif position[1] <= menuheight:
                        if window_y / 3  + 10 < position[0] < window_y / 3 + 42 and 60 < position[1] < 92:
                            game(highscore)

                #right mouse button places flags
                elif event.button == 3:
                    #loop thru flags
                    k = 0
                    for flag in flag_list:
                        #check if flag exists on location
                        if transform_int_to_coord(flag)[0] == position_fixed[0] and transform_int_to_coord(flag)[1] == position_fixed[1]:
                            flag_list.remove(transform_coordinate_to_int(position_fixed))
                            k += 1
                            break
                    #loop through clicked-on spots
                    l = 0
                    for clicked in clicked_list:
                        if clicked[0] == position_fixed[0] and clicked[1] == position_fixed[1]:
                            l += 1
                            break
                    if len(flag_list) < 10 and l < 1 and k < 1:
                        flag_list.append(transform_coordinate_to_int(position_fixed))

        # #debug clicks
        # def render_clickedlist(clicked_list):
        #     clicked_text = font.render("clicked on: " + str(len(clicked_list)), True, red)
        #     clicked_surface = clicked_text.get_rect()
        #     clicked_surface.midtop = (window_x - 100, 0)
        #     game_window.blit(clicked_text, clicked_surface)
        #     offset = 0
        #     for clicked in clicked_list:
        #         clickdebug_text = font.render(str(clicked), True, red)
        #         game_window.blit(clickdebug_text, (offset,offset))
        #         offset += 20
        # render_clickedlist(clicked_list)

        # #debug mines
        # def render_minesleft(mine_amount, mine_list):
        #     mine_text = font.render("Mines left: " + str(mine_amount), True, red)
        #     mine_surface = mine_text.get_rect()
        #     mine_surface.midtop = (window_x - 100, 0)
        #     game_window.blit(mine_text, mine_surface)
        #     #this is debug stuff to see if mines are being spawned
        #     offset = 0
        #     for mine in mine_list:
        #         minedebug_text = font.render(str(mine), True, red)
        #         game_window.blit(minedebug_text, (offset,offset))
        #         offset += 20
        # render_minesleft(len(mine_list), mine_list)

        # #debug flags
        # def render_flags(flag_list):
        #     mine_text = font.render("flags placed: " + str(len(flag_list)), True, red)
        #     mine_surface = mine_text.get_rect()
        #     mine_surface.midtop = (window_x - 100, 0)
        #     game_window.blit(mine_text, mine_surface)
        #     #this is debug stuff to see if mines are being spawned
        #     offset = 0
        #     for flag in flag_list:
        #         minedebug_text = font.render(str(flag), True, red)
        #         game_window.blit(minedebug_text, (offset,offset))
        #         offset += 20
        # render_flags(flag_list)

        # clicked_list.sort()
        # mine_list.sort()
        # flag_list.sort()
    
        #loop thru clicked spots and draw them white + show the number
        for coordinate in clicked_list:
            pygame.draw.rect(game_window, black, pygame.Rect(coordinate[0], coordinate[1], blockwidth, blockheight))
            pygame.draw.rect(game_window, white, pygame.Rect(coordinate[0] + padding, coordinate[1] + padding, blockwidth - 2 * padding, blockheight - 2 * padding))
            amount = find_adjecent(coordinate, mine_list)
            if amount == 0:
                game_window.blit(zeroimg, (coordinate[0] + 10, coordinate[1] + 10))
            if amount == 1:
                game_window.blit(oneimg, (coordinate[0] + 10, coordinate[1] + 10))
            if amount == 2:
                game_window.blit(twoimg, (coordinate[0] + 10, coordinate[1] + 10))
            if amount == 3:
                game_window.blit(threeimg, (coordinate[0] + 10, coordinate[1] + 10))
            if amount == 4:
                game_window.blit(fourimg, (coordinate[0] + 10, coordinate[1] + 10))
            if amount == 5:
                game_window.blit(fiveimg, (coordinate[0] + 10, coordinate[1] + 10))
            if amount == 6:
                game_window.blit(siximg, (coordinate[0] + 10, coordinate[1] + 10))
            if amount == 7:
                game_window.blit(sevenimg, (coordinate[0] + 10, coordinate[1] + 10))
            if amount == 8:
                game_window.blit(eightimg, (coordinate[0] + 10, coordinate[1] + 10))

        #show flags
        [pygame.draw.rect(game_window, pink, pygame.Rect(transform_int_to_coord(flag)[0] + padding, transform_int_to_coord(flag)[1] + padding, blockwidth - 2 * padding, blockheight - 2 * padding)) for flag in flag_list]
        [game_window.blit(flagimg, (transform_int_to_coord(flag)[0] + 10, transform_int_to_coord(flag)[1] + 10)) for flag in flag_list]

        #71 = gridsize(9) ^2 - 10 (total mines)
        #71 is the amount of entries in clicked_list when u win
        if len(clicked_list) == 71:
            #update highscore
            if highscore > secondspassed:
                highscore = secondspassed
            game_over(mine_list, flag_list, clicked_list, secondspassed, highscore)

        #display best time
        highscore_text = font.render('Best time: ' + str(highscore), True, red)
        highscore_text2 = highscore_text.get_rect()
        highscore_text2.midtop = (3 * window_x / 4, window_y / 10)
        game_window.blit(highscore_text, highscore_text2)

        #display time current attempt
        timespent_text = font.render('Round time: ' + str(secondspassed), True, red)
        timespent_text2 = timespent_text.get_rect()
        timespent_text2.midtop = (window_x / 4, window_y / 10)
        game_window.blit(timespent_text, timespent_text2)

        #display total mines
        totalmines_text = font.render('Total mines: 10', True, red)
        totalmines_text2 = totalmines_text.get_rect()
        totalmines_text2.midtop = (window_x / 4, window_y / 10 + 40)
        game_window.blit(totalmines_text, totalmines_text2)

        #display flags left
        flags_left = 10 - len(flag_list)
        flags_text = font.render('Flags left: ' + str(flags_left), True, red)
        flags_text2 = flags_text.get_rect()
        flags_text2.midtop = (3 * window_x / 4, window_y / 10 + 40)
        game_window.blit(flags_text, flags_text2)

        pygame.display.flip()


#this function basically just does coordinate,coordinate % blockheigt/width
#ex. blockheight/width 50 -> 433, 274 becomes 400,250
def normalise_coordinate(coordinate):
    grid_entry = transform_coordinate_to_int(coordinate)
    better_coordinate = transform_int_to_coord(grid_entry)
    return better_coordinate

#define this at its own function so we can call it recursively
def gen_amine(mine_list, press):
    #gen a number, this will be the mine's position on the grid
    #number is in the 0-80 range, includes 0. so 81 entries for our 9x9 field
    int ;newmine = random.randint(0, 80)
    #regen if click position matches mine position
    if newmine == int(press):
        newmine = gen_amine(mine_list, press)
    #check all mines
    for mine in mine_list:
    #if we have the same number, regen
        if mine == newmine:
            newmine = gen_amine(mine_list, press)
    return newmine

#helper function to transform int (0,80) grid slot
#to a coordinate for drawing stuff
def transform_int_to_coord(input):
    position = [0,1]

    result1 = input % gridsize
    position[0] = (result1 * blockwidth)

    nicenumber = input - result1
    result2 = nicenumber / gridsize
    position[1] = (result2 * blockheight + menuheight)
    return position

#helper function to do the opposite
#turn a coordinate, likely from a mouseclick into a grid slot
def transform_coordinate_to_int(coordinate):
    #inelegant implementations require inelegant solutions
    if coordinate[0] >= window_x - padding:
        result1 = 8
    else:
        remainder = coordinate[0] % blockwidth
        nicenumber = coordinate[0] - remainder
        result1 = nicenumber / blockwidth 
    #it does seem to work...
    if coordinate[1] >= window_y - padding:
        result2 = 8
    else:
        remainder = coordinate[1] % blockheight
        nicenumber = coordinate[1] - remainder
        result2 = (nicenumber - menuheight) / blockheight
    return int(result1 + (result2 * gridsize))

#check if a given position has a mine
def check_mine(position, mine_list):
    #search thru whole list of mines
    for mine in mine_list:
        grid_pressed = transform_coordinate_to_int(position)
        #find match
        if mine == grid_pressed:
            return True
    #getting thru the list means no match was found. return false
    return False

#check adjecent spots for mines. return amount as integer
def find_adjecent(position, mine_list):
    int ;amount = 0
    #check row above
    if position[1] >= menuheight + blockheight:
        if position[0] >= blockwidth:
            if check_mine([position[0] - blockwidth, position[1] - blockheight], mine_list) == True:
                amount += 1
        if check_mine([position[0], position[1] - blockwidth], mine_list) == True:
            amount += 1
        if position[0] < window_x - blockwidth - padding:
            if check_mine([position[0] + blockwidth, position[1] - blockheight], mine_list) == True:
                amount += 1
    #check own row
    if position[0] >= blockwidth:
        if check_mine([position[0] - blockwidth, position[1]], mine_list) == True:
            amount += 1
    if position[0] < window_x - blockwidth - padding:
        if check_mine([position[0] + blockwidth, position[1]], mine_list) == True:
            amount += 1
    #check row below
    if position[1] < window_y - blockheight - padding:
        if position[0] >= blockwidth:
            if check_mine([position[0] - blockwidth, position[1] + blockheight], mine_list) == True:
                amount += 1
        if check_mine([position[0], position[1] + blockheight], mine_list) == True:
            amount += 1
        if position[0] < window_x - blockwidth - padding:
            if check_mine([position[0] + blockwidth, position[1] + blockheight], mine_list) == True:
                amount += 1
    return amount

#handle end of match in case of losing
def game_over(mine_list, flag_list, clicked_list, time, highscore):

    mineimg = pygame.image.load('mine.png')
    #you died.
    #keep drawing the numbers
    for coordinate in clicked_list:
        pygame.draw.rect(game_window, white, pygame.Rect(coordinate[0] + padding, coordinate[1] + padding, blockwidth - 2 * padding, blockheight - 2 * padding))
        amount = find_adjecent(coordinate, mine_list)
        if amount == 0:
            game_window.blit(zeroimg, (coordinate[0] + 10, coordinate[1] + 10))
        if amount == 1:
            game_window.blit(oneimg, (coordinate[0] + 10, coordinate[1]+ 10))
        if amount == 2:
            game_window.blit(twoimg, (coordinate[0] + 10, coordinate[1] + 10))
        if amount == 3:
            game_window.blit(threeimg, (coordinate[0] + 10, coordinate[1] + 10))
        if amount == 4:
            game_window.blit(fourimg, (coordinate[0] + 10, coordinate[1] + 10))
        if amount == 5:
            game_window.blit(fiveimg, (coordinate[0] + 10, coordinate[1] + 10))
        if amount == 6:
            game_window.blit(siximg, (coordinate[0] + 10, coordinate[1] + 10))
        if amount == 7:
            game_window.blit(sevenimg, (coordinate[0] + 10, coordinate[1] + 10))
        if amount == 8:
            game_window.blit(eightimg, (coordinate[0] + 10, coordinate[1] + 10))

    #main 'end-loop'. works for both wins and losses
    while(1):
        correct_list = []
        normal_flag = []

        #do this if its a win
        if (len(clicked_list) == 71):
            #draw text
            game_over_text = font.render('YOU WON!!!', True, red)
            game_over_text2 = game_over_text.get_rect()
            game_over_text2.midtop = (window_x / 2, window_y / 10 - 40)
            game_window.blit(game_over_text, game_over_text2)
            game_window.blit(glassesimg, ((window_y / 3) + 10, 60))

            for event in pygame.event.get():
                #close game
                if event.type == pygame.QUIT:  
                    pygame.quit()
                    quit()
                    #mouse1 pressed
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    #track position[x][y]
                    position = pygame.mouse.get_pos()
                    if position[1] <= menuheight:
                        if window_y / 3 + 10 < position[0] < window_y / 3 + 42 and 60 < position[1] < 92:
                            game(highscore)
                pygame.display.flip()

        #reaching this code means we got a game over
        else:
            game_window.blit(deathimg, ((window_y / 3) + 10, 60))
            for event in pygame.event.get():
                #close game
                if event.type == pygame.QUIT:  
                    pygame.quit()
                    quit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    #track position[x][y]
                    position = pygame.mouse.get_pos()
                    if position[1] <= menuheight:
                        if window_y / 3 + 10 < position[0] < window_y / 3 + 42 and 60 < position[1] < 92:
                            game(highscore)

                #loop thru mines
                for mine in mine_list:
                    #draw each mine
                    minepos = transform_int_to_coord(mine)
                    pygame.draw.rect(game_window, red, pygame.Rect(minepos[0] + padding, minepos[1] + padding, blockwidth - 2 * padding, blockheight - 2 * padding))
                    game_window.blit(mineimg, (minepos[0] + 9, minepos[1] + 9))

                #loop thru flags
                for flag in flag_list:
                    for mine in mine_list:
                        #note down any flags and wether those have hit a mine
                        if flag == mine:
                            correct_list.append(mine)
                        else:
                            normal_flag.append(flag)

                #draw flags normally (these are ones that missed)
                for pinkflag in normal_flag:
                    minepos2 = transform_int_to_coord(pinkflag)
                    pygame.draw.rect(game_window, pink, pygame.Rect(minepos2[0] + padding, minepos2[1] + padding, blockwidth - 2 * padding, blockheight - 2 * padding))
                    game_window.blit(wrongflagimg, (minepos2[0] + 10, minepos2[1] + 10))

                #draw victorious flags
                for greenflag in correct_list:
                    minepos3 = transform_int_to_coord(greenflag)
                    pygame.draw.rect(game_window, green, pygame.Rect(minepos3[0] + padding, minepos3[1] + padding, blockwidth - 2 *padding, blockheight - 2 * padding))
                    game_window.blit(mineimg, (minepos3[0] + 9, minepos3[1] + 9))

                #draw text
                game_over_text = font.render('You died!', True, red)
                game_over_text2 = game_over_text.get_rect()
                game_over_text2.midtop = (window_x / 2, window_y / 10 - 40)
                game_window.blit(game_over_text, game_over_text2)

                pygame.display.flip()

        #display best time
        highscore_text = font.render('Best time: ' + str(highscore), True, red)
        highscore_text2 = highscore_text.get_rect()
        highscore_text2.midtop = (3 * window_x / 4, window_y / 10)
        game_window.blit(highscore_text, highscore_text2)

        #display time current attempt
        timespent_text = font.render('Round time: ' + str(time), True, red)
        timespent_text2 = timespent_text.get_rect()
        timespent_text2.midtop = (window_x / 4, window_y / 10)
        game_window.blit(timespent_text, timespent_text2)

        #display total mines
        totalmines_text = font.render('Total mines: 10', True, red)
        totalmines_text2 = totalmines_text.get_rect()
        totalmines_text2.midtop = (window_x / 4, window_y / 10 + 40)
        game_window.blit(totalmines_text, totalmines_text2)

        #display flags left
        flags_left = 10 - len(flag_list)
        flags_text = font.render('Flags left: ' + str(flags_left), True, red)
        flags_text2 = flags_text.get_rect()
        flags_text2.midtop = (3 * window_x / 4, window_y / 10 + 40)
        game_window.blit(flags_text, flags_text2)

        pygame.display.flip()

#initialise game with highscore set to 99
game(99)