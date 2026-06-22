import tkinter as tk
from tkinter import ttk, messagebox
import time

from Algorithms import bfsSearch, dfsSearch, ucsSearch, astarSearch

COLORS = {
    'free': '#FFFFFF',
    'blocked': '#1A1A2E',
    'start': '#00D9FF',
    'goal': '#FF6B9D',
    'visited': '#A78BFA',
    'path': '#FFD93D',
    'grid_line': '#E5E7EB',
    'bg_main': '#0F172A',
    'bg_card': '#1E293B',
    'accent_primary': '#3B82F6',
    'accent_success': '#10B981',
    'accent_danger': '#EF4444',
    'text_light': '#F1F5F9',
    'text_dark': '#0F172A',
    'button_hover': '#2563EB',
}

CELL_FREE = 0
CELL_BLOCKED = 1

STATE_FREE = 'free'
STATE_BLOCKED = 'blocked'
STATE_START = 'start'
STATE_GOAL = 'goal'
STATE_VISITED = 'visited'
STATE_PATH = 'path'


class PathfindingGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Pathfinding Visualizer")
        self.root.configure(bg=COLORS['bg_main'])

        self.root.geometry("1500x900")
        self.root.resizable(True, True)

        self.rows = 20
        self.cols = 30
        self.cellSize = 20

        self.grid = None
        self.initGrid()

        self.costGrid = None
        self.initCostGrid()

        self.displayStates = None
        self.initDisplayStates()

        self.startCell = None
        self.goalCell = None

        self.placingMode = 'block'
        self.selectedAlgorithm = tk.StringVar(value='BFS')

        self.isRunning = False

        self.canvas = None
        self.cellIds = {}

        self.animationSpeed = tk.DoubleVar(value=0.02)

        self.createUI()

    def initGrid(self):
        self.grid = []
        for i in range(self.rows):
            row = []
            for j in range(self.cols):
                row = row + [CELL_FREE]
            self.grid = self.grid + [row]

    def initCostGrid(self):
        self.costGrid = []
        for i in range(self.rows):
            row = []
            for j in range(self.cols):
                row = row + [1]
            self.costGrid = self.costGrid + [row]

    def initDisplayStates(self):
        self.displayStates = []
        for i in range(self.rows):
            row = []
            for j in range(self.cols):
                row = row + [STATE_FREE]
            self.displayStates = self.displayStates + [row]

    def createUI(self):
        mainCanvas = tk.Canvas(self.root, bg=COLORS['bg_main'], highlightthickness=0)
        scrollbar = tk.Scrollbar(self.root, orient="vertical", command=mainCanvas.yview)
        scrollableFrame = tk.Frame(mainCanvas, bg=COLORS['bg_main'])

        scrollableFrame.bind(
            "<Configure>",
            lambda e: mainCanvas.configure(scrollregion=mainCanvas.bbox("all"))
        )

        mainCanvas.create_window((0, 0), window=scrollableFrame, anchor="nw")
        mainCanvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        mainCanvas.pack(side="left", fill="both", expand=True)

        def onMousewheel(event):
            mainCanvas.yview_scroll(int(-1*(event.delta/120)), "units")
        mainCanvas.bind_all("<MouseWheel>", onMousewheel)

        mainContainer = tk.Frame(scrollableFrame, bg=COLORS['bg_main'])
        mainContainer.pack(fill='both', expand=True, padx=20, pady=20)

        topSection = tk.Frame(mainContainer, bg=COLORS['bg_main'])
        topSection.pack(fill='x', pady=(0, 15))

        titleFrame = tk.Frame(topSection, bg=COLORS['bg_card'], relief='flat')
        titleFrame.pack(fill='x', pady=(0, 10))

        titleLabel = tk.Label(
            titleFrame,
            text="🔷 AI PATHFINDING VISUALIZER",
            font=('Segoe UI', 22, 'bold'),
            bg=COLORS['bg_card'],
            fg=COLORS['text_light'],
            pady=15
        )
        titleLabel.pack()

        subtitleLabel = tk.Label(
            titleFrame,
            text="Visualize intelligent search algorithms in real-time",
            font=('Segoe UI', 10),
            bg=COLORS['bg_card'],
            fg='#94A3B8'
        )
        subtitleLabel.pack(pady=(0, 12))

        contentFrame = tk.Frame(mainContainer, bg=COLORS['bg_main'])
        contentFrame.pack(fill='both', expand=True)

        leftControls = tk.Frame(contentFrame, bg=COLORS['bg_main'])
        leftControls.pack(side='left', fill='y', padx=(0, 10))

        self.createGridControls(leftControls)
        self.createPlacementControls(leftControls)

        middleSection = tk.Frame(contentFrame, bg=COLORS['bg_main'])
        middleSection.pack(side='left', padx=5)

        self.createGridCanvas(middleSection)

        rightSection = tk.Frame(contentFrame, bg=COLORS['bg_main'])
        rightSection.pack(side='left', fill='y', padx=(10, 0))

        self.createAlgorithmPanel(rightSection)
        self.createExecutionPanel(rightSection)
        self.createSpeedControl(rightSection)

        bottomSection = tk.Frame(mainContainer, bg=COLORS['bg_main'])
        bottomSection.pack(fill='x', pady=(12, 0))

        self.createStatusBar(bottomSection)
        self.createLegend(bottomSection)

    def createGridControls(self, parent):
        gridFrame = tk.LabelFrame(
            parent,
            text="⚙️ Grid Configuration",
            font=('Segoe UI', 10, 'bold'),
            bg=COLORS['bg_card'],
            fg=COLORS['text_light'],
            relief='flat',
            bd=2
        )
        gridFrame.pack(fill='x', pady=(0, 10))

        innerFrame = tk.Frame(gridFrame, bg=COLORS['bg_card'])
        innerFrame.pack(padx=15, pady=10)

        tk.Label(innerFrame, text="Rows:", bg=COLORS['bg_card'],
                fg=COLORS['text_light'], font=('Segoe UI', 9)).grid(row=0, column=0, padx=5, pady=5)
        self.rowsVar = tk.StringVar(value=str(self.rows))
        rowsEntry = tk.Entry(innerFrame, textvariable=self.rowsVar, width=6,
                            font=('Segoe UI', 9), bg='#334155', fg='white',
                            relief='flat', insertbackground='white')
        rowsEntry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(innerFrame, text="Cols:", bg=COLORS['bg_card'],
                fg=COLORS['text_light'], font=('Segoe UI', 9)).grid(row=0, column=2, padx=5, pady=5)
        self.colsVar = tk.StringVar(value=str(self.cols))
        colsEntry = tk.Entry(innerFrame, textvariable=self.colsVar, width=6,
                            font=('Segoe UI', 9), bg='#334155', fg='white',
                            relief='flat', insertbackground='white')
        colsEntry.grid(row=0, column=3, padx=5, pady=5)

        applyBtn = tk.Button(
            innerFrame,
            text="Apply",
            command=self.applyGridSize,
            bg=COLORS['accent_primary'],
            fg='white',
            font=('Segoe UI', 9, 'bold'),
            relief='flat',
            cursor='hand2',
            padx=15,
            pady=5
        )
        applyBtn.grid(row=0, column=4, padx=10, pady=5)
        applyBtn.bind('<Enter>', lambda e: applyBtn.config(bg=COLORS['button_hover']))
        applyBtn.bind('<Leave>', lambda e: applyBtn.config(bg=COLORS['accent_primary']))

    def createPlacementControls(self, parent):
        placementFrame = tk.LabelFrame(
            parent,
            text="🎯 Placement Tools",
            font=('Segoe UI', 10, 'bold'),
            bg=COLORS['bg_card'],
            fg=COLORS['text_light'],
            relief='flat',
            bd=2
        )
        placementFrame.pack(fill='x', pady=(0, 10))

        modes = [
            ('🧱 Draw Walls', 'block', COLORS['blocked']),
            ('▶️ Place Start', 'start', COLORS['start']),
            ('🎯 Place Goal', 'goal', COLORS['goal'])
        ]

        for text, mode, color in modes:
            btn = tk.Button(
                placementFrame,
                text=text,
                command=lambda m=mode: self.setPlacementMode(m),
                bg=color,
                fg='white',
                font=('Segoe UI', 10, 'bold'),
                relief='flat',
                cursor='hand2',
                pady=12,
                padx=10
            )
            btn.pack(fill='x', padx=15, pady=5)

            if mode == 'block':
                self.blockBtn = btn
            elif mode == 'start':
                self.startBtn = btn
            elif mode == 'goal':
                self.goalBtn = btn

        self.blockBtn.config(relief='sunken', bg='#0F1419')

    def createGridCanvas(self, parent):
        canvasFrame = tk.Frame(parent, bg=COLORS['bg_card'], relief='flat', bd=2)
        canvasFrame.pack(padx=10, pady=10)

        canvasWidth = self.cols * self.cellSize
        canvasHeight = self.rows * self.cellSize

        self.canvas = tk.Canvas(
            canvasFrame,
            width=canvasWidth,
            height=canvasHeight,
            bg='#F8FAFC',
            highlightthickness=0,
            relief='flat'
        )
        self.canvas.pack(padx=3, pady=3)

        self.canvas.bind('<Button-1>', self.onCanvasClick)
        self.canvas.bind('<B1-Motion>', self.onCanvasDrag)

        self.drawGrid()

    def createAlgorithmPanel(self, parent):
        algoFrame = tk.LabelFrame(
            parent,
            text="🧠 Algorithm Selection",
            font=('Segoe UI', 11, 'bold'),
            bg=COLORS['bg_card'],
            fg=COLORS['text_light'],
            relief='flat',
            bd=2
        )
        algoFrame.pack(fill='x', pady=(0, 15))

        algorithms = [
            ('BFS', 'Breadth-First Search'),
            ('DFS', 'Depth-First Search'),
            ('UCS', 'Uniform Cost Search'),
            ('A* (Manhattan)', 'A* Manhattan Distance'),
            ('A* (Euclidean)', 'A* Euclidean Distance')
        ]

        for algo, description in algorithms:
            frame = tk.Frame(algoFrame, bg=COLORS['bg_card'])
            frame.pack(fill='x', padx=15, pady=5)

            rb = tk.Radiobutton(
                frame,
                text=algo,
                variable=self.selectedAlgorithm,
                value=algo,
                font=('Segoe UI', 10, 'bold'),
                bg=COLORS['bg_card'],
                fg=COLORS['text_light'],
                selectcolor=COLORS['accent_primary'],
                activebackground=COLORS['bg_card'],
                activeforeground='white',
                cursor='hand2',
                bd=0,
                highlightthickness=0
            )
            rb.pack(anchor='w')

            descLabel = tk.Label(
                frame,
                text=description,
                font=('Segoe UI', 8),
                bg=COLORS['bg_card'],
                fg='#94A3B8'
            )
            descLabel.pack(anchor='w', padx=(25, 0))

    def createExecutionPanel(self, parent):
        execFrame = tk.Frame(parent, bg=COLORS['bg_card'], relief='flat', bd=2)
        execFrame.pack(fill='x', pady=(0, 15))

        tk.Label(
            execFrame,
            text="⚡ Actions",
            font=('Segoe UI', 11, 'bold'),
            bg=COLORS['bg_card'],
            fg=COLORS['text_light']
        ).pack(pady=(15, 10))

        runBtn = tk.Button(
            execFrame,
            text="▶️ RUN ALGORITHM",
            command=self.runAlgorithm,
            bg=COLORS['accent_success'],
            fg='white',
            font=('Segoe UI', 12, 'bold'),
            relief='flat',
            cursor='hand2',
            pady=15
        )
        runBtn.pack(fill='x', padx=15, pady=5)
        runBtn.bind('<Enter>', lambda e: runBtn.config(bg='#059669'))
        runBtn.bind('<Leave>', lambda e: runBtn.config(bg=COLORS['accent_success']))

        clearBtn = tk.Button(
            execFrame,
            text="🔄 Clear Path",
            command=self.clearPath,
            bg=COLORS['accent_primary'],
            fg='white',
            font=('Segoe UI', 10, 'bold'),
            relief='flat',
            cursor='hand2',
            pady=10
        )
        clearBtn.pack(fill='x', padx=15, pady=5)
        clearBtn.bind('<Enter>', lambda e: clearBtn.config(bg=COLORS['button_hover']))
        clearBtn.bind('<Leave>', lambda e: clearBtn.config(bg=COLORS['accent_primary']))

        resetBtn = tk.Button(
            execFrame,
            text="🗑️ Reset Grid",
            command=self.resetGrid,
            bg=COLORS['accent_danger'],
            fg='white',
            font=('Segoe UI', 10, 'bold'),
            relief='flat',
            cursor='hand2',
            pady=10
        )
        resetBtn.pack(fill='x', padx=15, pady=(5, 15))
        resetBtn.bind('<Enter>', lambda e: resetBtn.config(bg='#DC2626'))
        resetBtn.bind('<Leave>', lambda e: resetBtn.config(bg=COLORS['accent_danger']))

    def createSpeedControl(self, parent):
        speedFrame = tk.LabelFrame(
            parent,
            text="⚡ Animation Speed",
            font=('Segoe UI', 10, 'bold'),
            bg=COLORS['bg_card'],
            fg=COLORS['text_light'],
            relief='flat',
            bd=2
        )
        speedFrame.pack(fill='x')

        innerFrame = tk.Frame(speedFrame, bg=COLORS['bg_card'])
        innerFrame.pack(padx=15, pady=10)

        tk.Label(innerFrame, text="Slow", bg=COLORS['bg_card'],
                fg='#94A3B8', font=('Segoe UI', 8)).pack(side='left')

        speedScale = tk.Scale(
            innerFrame,
            from_=0.001,
            to=0.1,
            resolution=0.001,
            orient='horizontal',
            variable=self.animationSpeed,
            bg=COLORS['bg_card'],
            fg=COLORS['text_light'],
            highlightthickness=0,
            troughcolor='#334155',
            activebackground=COLORS['accent_primary'],
            length=150,
            showvalue=0
        )
        speedScale.pack(side='left', padx=10)

        tk.Label(innerFrame, text="Fast", bg=COLORS['bg_card'],
                fg='#94A3B8', font=('Segoe UI', 8)).pack(side='left')

    def createStatusBar(self, parent):
        statusFrame = tk.Frame(parent, bg=COLORS['bg_card'], relief='flat', bd=2)
        statusFrame.pack(fill='x', pady=(0, 10))

        self.statusVar = tk.StringVar(value="ready to visualize pathfinding algorithms")
        statusLabel = tk.Label(
            statusFrame,
            textvariable=self.statusVar,
            font=('Segoe UI', 10),
            bg=COLORS['bg_card'],
            fg=COLORS['text_light'],
            anchor='w',
            padx=20,
            pady=12
        )
        statusLabel.pack(fill='x')

    def createLegend(self, parent):
        legendFrame = tk.LabelFrame(
            parent,
            text="📖 Legend",
            font=('Segoe UI', 10, 'bold'),
            bg=COLORS['bg_card'],
            fg=COLORS['text_light'],
            relief='flat',
            bd=2
        )
        legendFrame.pack(fill='x')

        innerFrame = tk.Frame(legendFrame, bg=COLORS['bg_card'])
        innerFrame.pack(padx=15, pady=10)

        legendItems = [
            ('Free Cell', COLORS['free'], COLORS['text_dark']),
            ('Blocked', COLORS['blocked'], 'white'),
            ('Start', COLORS['start'], 'white'),
            ('Goal', COLORS['goal'], 'white'),
            ('Visited', COLORS['visited'], 'white'),
            ('Path', COLORS['path'], COLORS['text_dark'])
        ]

        for text, bg, fg in legendItems:
            frame = tk.Frame(innerFrame, bg=COLORS['bg_card'])
            frame.pack(side='left', padx=8)

            colorBox = tk.Label(
                frame,
                text="   ",
                bg=bg,
                relief='solid',
                bd=1,
                font=('Segoe UI', 10)
            )
            colorBox.pack(side='left', padx=(0, 5))

            label = tk.Label(
                frame,
                text=text,
                font=('Segoe UI', 9),
                bg=COLORS['bg_card'],
                fg=COLORS['text_light']
            )
            label.pack(side='left')

    def drawGrid(self):
        self.canvas.delete('all')
        self.cellIds = {}

        for row in range(self.rows):
            for col in range(self.cols):
                x1 = col * self.cellSize
                y1 = row * self.cellSize
                x2 = x1 + self.cellSize
                y2 = y1 + self.cellSize

                state = self.displayStates[row][col]
                color = COLORS[state]

                rectId = self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color,
                    outline=COLORS['grid_line'],
                    width=1
                )

                self.cellIds[(row, col)] = rectId

    def onCanvasClick(self, event):
        col = event.x // self.cellSize
        row = event.y // self.cellSize

        if 0 <= row < self.rows and 0 <= col < self.cols:
            self.handleCellInteraction(row, col)

    def onCanvasDrag(self, event):
        if self.placingMode == 'block':
            col = event.x // self.cellSize
            row = event.y // self.cellSize

            if 0 <= row < self.rows and 0 <= col < self.cols:
                self.handleCellInteraction(row, col)

    def handleCellInteraction(self, row, col):
        if self.isRunning:
            return

        if self.placingMode == 'block':
            if self.displayStates[row][col] in [STATE_FREE, STATE_BLOCKED]:
                if self.grid[row][col] == CELL_FREE:
                    self.grid[row][col] = CELL_BLOCKED
                    self.displayStates[row][col] = STATE_BLOCKED
                else:
                    self.grid[row][col] = CELL_FREE
                    self.displayStates[row][col] = STATE_FREE
                self.updateCell(row, col)

        elif self.placingMode == 'start':
            if self.startCell:
                oldRow, oldCol = self.startCell
                self.displayStates[oldRow][oldCol] = STATE_FREE
                self.updateCell(oldRow, oldCol)

            self.startCell = (row, col)
            self.displayStates[row][col] = STATE_START
            self.grid[row][col] = CELL_FREE
            self.updateCell(row, col)
            self.statusVar.set(f"start position set at ({row}, {col})")

        elif self.placingMode == 'goal':
            if self.goalCell:
                oldRow, oldCol = self.goalCell
                self.displayStates[oldRow][oldCol] = STATE_FREE
                self.updateCell(oldRow, oldCol)

            self.goalCell = (row, col)
            self.displayStates[row][col] = STATE_GOAL
            self.grid[row][col] = CELL_FREE
            self.updateCell(row, col)
            self.statusVar.set(f"goal position set at ({row}, {col})")

    def updateCell(self, row, col):
        if (row, col) in self.cellIds:
            state = self.displayStates[row][col]
            color = COLORS[state]
            self.canvas.itemconfig(self.cellIds[(row, col)], fill=color)

    def setPlacementMode(self, mode):
        self.placingMode = mode

        self.blockBtn.config(relief='flat', bg=COLORS['blocked'])
        self.startBtn.config(relief='flat', bg=COLORS['start'])
        self.goalBtn.config(relief='flat', bg=COLORS['goal'])

        if mode == 'block':
            self.blockBtn.config(relief='sunken', bg='#0F1419')
            self.statusVar.set("mode: draw walls - click and drag to create obstacles")
        elif mode == 'start':
            self.startBtn.config(relief='sunken', bg='#00A3CC')
            self.statusVar.set("mode: place start - click to set starting position")
        elif mode == 'goal':
            self.goalBtn.config(relief='sunken', bg='#CC4D6E')
            self.statusVar.set("mode: place goal - click to set goal position")

    def applyGridSize(self):
        try:
            newRows = int(self.rowsVar.get())
            newCols = int(self.colsVar.get())

            if newRows < 10 or newRows > 50:
                messagebox.showerror("invalid size", "rows must be between 10 and 50")
                return

            if newCols < 10 or newCols > 50:
                messagebox.showerror("invalid size", "columns must be between 10 and 50")
                return

            self.rows = newRows
            self.cols = newCols

            self.initGrid()
            self.initCostGrid()
            self.initDisplayStates()
            self.startCell = None
            self.goalCell = None

            self.canvas.config(
                width=self.cols * self.cellSize,
                height=self.rows * self.cellSize
            )

            self.drawGrid()
            self.statusVar.set(f"grid resized to {newRows}×{newCols}")

        except ValueError:
            messagebox.showerror("invalid input", "please enter valid numbers")

    def clearPath(self):
        for row in range(self.rows):
            for col in range(self.cols):
                if self.displayStates[row][col] in [STATE_VISITED, STATE_PATH]:
                    self.displayStates[row][col] = STATE_FREE
                    self.updateCell(row, col)

        if self.startCell:
            row, col = self.startCell
            self.displayStates[row][col] = STATE_START
            self.updateCell(row, col)

        if self.goalCell:
            row, col = self.goalCell
            self.displayStates[row][col] = STATE_GOAL
            self.updateCell(row, col)

        self.statusVar.set("path cleared - grid configuration preserved")

    def resetGrid(self):
        self.initGrid()
        self.initCostGrid()
        self.initDisplayStates()
        self.startCell = None
        self.goalCell = None
        self.drawGrid()
        self.statusVar.set("grid reset - all cells cleared")

    def runAlgorithm(self):
        if not self.startCell:
            messagebox.showwarning("missing start", "please set a start position first")
            return

        if not self.goalCell:
            messagebox.showwarning("missing goal", "please set a goal position first")
            return

        if self.isRunning:
            return

        self.clearPath()

        algo = self.selectedAlgorithm.get()
        self.statusVar.set(f"running {algo}...")
        self.isRunning = True

        self.root.update()
        self.root.after(100, lambda: self.executeAlgorithm(algo))

    def executeAlgorithm(self, algo):
        try:
            def visualizeStep(row, col, state):
                self.displayStates[row][col] = state
                self.updateCell(row, col)
                self.root.update()

            visited = None
            path = None
            totalCost = None
            delay = self.animationSpeed.get()

            if algo == 'BFS':
                visited, path = bfsSearch(
                    self.grid, self.startCell, self.goalCell,
                    visualizeStep, delay=delay
                )
            elif algo == 'DFS':
                visited, path = dfsSearch(
                    self.grid, self.startCell, self.goalCell,
                    visualizeStep, delay=delay
                )
            elif algo == 'UCS':
                visited, path, totalCost = ucsSearch(
                    self.grid, self.startCell, self.goalCell,
                    self.costGrid, visualizeStep, delay=delay
                )
            elif algo == 'A* (Manhattan)':
                visited, path, totalCost = astarSearch(
                    self.grid, self.startCell, self.goalCell,
                    heuristic='manhattan',
                    visualizeCallback=visualizeStep,
                    delay=delay
                )
            elif algo == 'A* (Euclidean)':
                visited, path, totalCost = astarSearch(
                    self.grid, self.startCell, self.goalCell,
                    heuristic='euclidean',
                    visualizeCallback=visualizeStep,
                    delay=delay
                )

            if path is None:
                messagebox.showwarning(
                    "no path found",
                    f"{algo} could not find a path\ngoal may be unreachable"
                )
                self.statusVar.set(f"{algo} - no path found")
            else:
                time.sleep(0.3)

                for cell in path:
                    row, col = cell
                    if cell != self.startCell and cell != self.goalCell:
                        self.displayStates[row][col] = 'path'
                        self.updateCell(row, col)

                startRow, startCol = self.startCell
                self.displayStates[startRow][startCol] = 'start'
                self.updateCell(startRow, startCol)

                goalRow, goalCol = self.goalCell
                self.displayStates[goalRow][goalCol] = 'goal'
                self.updateCell(goalRow, goalCol)

                if totalCost is not None:
                    self.statusVar.set(
                        f"{algo} complete! path: {len(path)} steps | "
                        f"cost: {totalCost} | visited: {len(visited)} cells"
                    )
                else:
                    self.statusVar.set(
                        f"{algo} complete! path: {len(path)} steps | "
                        f"visited: {len(visited)} cells"
                    )

        except Exception as e:
            messagebox.showerror("error", f"algorithm error: {str(e)}")
            self.statusVar.set(f"error running {algo}")

        finally:
            self.isRunning = False


def main():
    root = tk.Tk()
    app = PathfindingGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
