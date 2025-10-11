Эмулятор терминала UNIX-подобной системы, реализованный в виде CLI-приложения.

# Архитектура приложения:

project/    
├── OS.py                  # Основной файл эмулятора   
├── VirtualFileSystem.py   # Реализация VFS   
├── VFSFile.py             # Класс файла VFS   
├── BFinterp.py            # Интерпретатор Brainfuck  
├── vfs.xml                # XML с файловой системой  
└── readme.md              # Документация

# Класс ShellEmulator:

Основной класс программы

## Поддерживаемые команды:
- exit	Выход из эмулятора	
- ls	Список файлов и директорий	-m (права), -a (все файлы)  
- cd	Смена директории	путь  
- cat	Вывод содержимого файла	файл(ы)  
- pwd	Текущая директория  
- echo	Вывод текста	текст  
- bf	Запуск интерпретатора Brainfuck  
- tail	Вывод конца файла	-n (количество строк), файл(ы)  
- history	История команд	
- chmod	Изменение прав доступа	режим, файл(ы)  
- sudo	Выполнение с правами root	команда или on/off  
- whoami	Текущий пользователь	

## Основные методы:
- run() - метод запуска приложения  
- run_script() - метод запуска тестовых скриптов с отображением диалога пользователя и программы  
- execute_command() - метод выполнения введенной команды  

# Класс VirtualFileSystem:

Отвечает за загрузку и обработку виртуальной файловой системы, реализованной в xml-файле

## Основные методы:
- normalize_path(path) - нормализует путь 
- get_file(path) - возвращает объект файла по пути
- create_file(path, content, is_directory, permissions, owner, group) - создает файл или директорию в VFS
- list_directory(path) - возвращает список содержимого директории
- load_from_xml() - загружает VFS из XML-строки
    
# Класс VFSFile:

Представляет файл или директорию в виртуальной файловой системе

## Поля:
- name - имя файла/директории  
- content - содержание  
- is_directory - директория или нет  
- children - дочерние элементы(для директорий)  
- permissions - права доступа  
- owner - владелец элемента  
- group - владелец элемента в группе  

# Запуск программы:
    python OS.py 

# Запуск в режиме тестового скрипта:
    python OS.py --script 'Script/path' -ex

# Пример использования:
    Emulator
    user@DESKTOP:~$ ls
    notes.txt	(file)
    todo.txt	(file)
    welcome.txt	(file)
    user@DESKTOP:~$ ls -m
    rw-------	user	notes.txt	(file)
    rw-r--r--	user	todo.txt	(file)
    rw-r--r--	user	welcome.txt	(file)
    user@DESKTOP:~$ cd ..
    user@DESKTOP:/home$ ls -m
    rwx------	user	user	(dir)
    user@DESKTOP:/home$ chmod g+rw user
    user@DESKTOP:/home$ ls -m
    rwxrw----	user	user	(dir)
    user@DESKTOP:/home$ exit
