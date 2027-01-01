NOMES_POR_PAIS = {
    "Virginia": [
        "Robert E. Lee", "Thomas Jefferson", "George Washington", "Patrick Henry", "James Madison",
        "John Tyler", "Zachary Taylor", "Woodrow Wilson", "Harry Truman", "Ronald Reagan",
        "Mary Washington", "Eleanor Lee", "Martha Jefferson", "Anne Madison", "Elizabeth Monroe",
        "William Richmond", "James Arlington", "Robert Alexandria", "Charles Richmond", "George Petersburg",
        "Thomas Newport", "Samuel Charlottesville", "John Roanoke", "Michael Lynch", "David Fairfax",
        "Sarah Winchester", "Jennifer Richmond", "Amanda Lynchburg", "Jessica Alexandria", "Laura Arlington"
    ],
    "United States (Other)": [
        "John Smith", "Mary Johnson", "Robert Brown", "Patricia Davis", "Michael Wilson",
        "Jennifer Moore", "David Taylor", "Linda Anderson", "James Thomas", "Barbara Jackson",
        "Christopher White", "Susan Harris", "Daniel Martin", "Jessica Thompson", "Matthew Garcia",
        "Sarah Martinez", "Anthony Robinson", "Karen Clark", "Mark Rodriguez", "Nancy Lewis",
        "Donald Lee", "Lisa Walker", "Steven Hall", "Betty Allen", "Paul Young",
        "Margaret King", "Andrew Wright", "Brenda Lopez", "Joshua Hill", "Sandra Scott"
    ],
    "Canada": [
        "James Smith", "Mary Johnson", "Robert Williams", "Patricia Brown", "Michael Davis",
        "Jennifer Miller", "David Wilson", "Linda Moore", "Richard Taylor", "Barbara Anderson",
        "Joseph Thomas", "Susan Jackson", "Thomas White", "Jessica Harris", "Charles Martin",
        "Sarah Thompson", "Christopher Garcia", "Karen Martinez", "Daniel Robinson", "Nancy Clark",
        "Matthew Rodriguez", "Lisa Lewis", "Anthony Lee", "Betty Walker", "Mark Hall"
    ],
    "United Kingdom": [
        "John Smith", "Mary Johnson", "Robert Williams", "Patricia Brown", "Michael Davis",
        "Jennifer Miller", "David Wilson", "Linda Moore", "Richard Taylor", "Barbara Anderson",
        "Joseph Thomas", "Susan Jackson", "Thomas White", "Jessica Harris", "Charles Martin",
        "Sarah Thompson", "Christopher Garcia", "Karen Martinez", "Daniel Robinson", "Nancy Clark",
        "Matthew Lee", "Lisa Walker", "Anthony Hall", "Betty Allen", "Mark Young"
    ],
    "Australia": [
        "John Smith", "Mary Johnson", "Robert Williams", "Patricia Brown", "Michael Davis",
        "Jennifer Miller", "David Wilson", "Linda Moore", "Richard Taylor", "Barbara Anderson",
        "Joseph Thomas", "Susan Jackson", "Thomas White", "Jessica Harris", "Charles Martin",
        "Sarah Thompson", "Christopher Garcia", "Karen Martinez", "Daniel Robinson", "Nancy Clark",
        "Matthew Lee", "Lisa Walker", "Anthony Hall", "Betty Allen", "Mark Young"
    ],
    "Brazil": [
        "João Silva", "Maria Santos", "José Oliveira", "Ana Costa", "Carlos Ferreira",
        "Pedro Alves", "Francisco Gomes", "Mariana Rodrígues", "Rúben Martins", "Teresa Neves",
        "Gonçalo Sousa", "Conceição Dias", "Nuno Coutinho", "Amélia Teixeira", "Óscar Machado",
        "Benedita Campos", "Vitor Freitas", "Fernanda Ramos", "Bruno Correia", "Filipa Moura",
        "Sérgio Barbosa", "Joana Vilar", "Duarte Lopes", "Inês Carvalho", "Diogo Mendes"
    ],
    "Mexico": [
        "Juan García", "María López", "Carlos Rodríguez", "Ana Martínez", "Miguel Hernández",
        "Rosa Pérez", "Francisco Sánchez", "Juana González", "José Díaz", "María García",
        "Antonio Ramírez", "Carmen Flores", "Vicente Morales", "Josefina Torres", "Alfredo Castro",
        "Blanca Ruiz", "Domingo Jiménez", "Petra Vargas", "Emilio Vega", "Concepción Ríos"
    ],
    "Hong Kong": [
        "Wong Cheng", "Chan Mei", "Lee Ming", "Ho Yan", "Lau Kai",
        "Cheung Ling", "Ng Chi", "Chow Fang", "Poon Siu", "Yip Mui",
        "Tang Bo", "Lam Ying", "Yuen Hua", "Fung Ling", "Siu Chi",
        "Tong May", "Kwok David", "Ma Ling", "Chui Anna", "Szeto George"
    ],
    "Singapore": [
        "Ng Wei", "Tan Li", "Lee Ming", "Chua Ying", "Lim Kai",
        "Goh Fang", "Ong Siu", "Koh Lin", "Yap Hui", "Teo Cheng",
        "Khoo David", "Ang Ling", "Tay Su", "Wong Peter", "Lau May",
        "Chew Anna", "Chia George", "Gan David", "Yeo Ling", "Ho Anna"
    ],
    "India": [
        "Rajesh Kumar", "Priya Singh", "Amit Patel", "Anjali Sharma", "Arjun Das",
        "Divya Iyer", "Suresh Reddy", "Neha Gupta", "Vikram Rao", "Pooja Menon",
        "Rohan Sinha", "Kavya Nair", "Arun Pandey", "Sneha Joshi", "Nitin Chopra",
        "Isha Saxena", "Sanjay Kulkarni", "Riya Bhattacharya", "Akshay Verma", "Ananya Desai"
    ]
}

def gerar_nome_real_por_pais(pais):
    import random
    nomes = NOMES_POR_PAIS.get(pais, NOMES_POR_PAIS["United States"])
    return random.choice(nomes)
